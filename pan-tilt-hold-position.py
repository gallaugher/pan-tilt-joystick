# pan-tilt-hold-position.py
import time, board, analogio, pwmio
from adafruit_motor import servo

# === Tunables ===
LOOP_DELAY = 0.02          # seconds between updates
DEADZONE = 0.08            # ± around center (0..1 normalized)
CALIBRATION_MS = 400       # sample center for this long on boot

# Step sizes (degrees per update) by deflection quartile
STEP_Q1 = 0.5              # 0..25% deflection
STEP_Q2 = 1.0              # 25..50%
STEP_Q3 = 2.0              # 50..75%
STEP_Q4 = 3.0              # 75..100%

# Optional axis reversals (set to -1 to invert, +1 to keep as-is)
X_DIR = +1                 # pan: right positive
Y_DIR = +1                 # tilt: forward positive

# === Servos ===
pwm_x = pwmio.PWMOut(board.GP14, frequency=50)   # X axis (pan)
x_servo = servo.Servo(pwm_x, min_pulse=500, max_pulse=2500)
pwm_y = pwmio.PWMOut(board.GP15, frequency=50)   # Y axis (tilt)
y_servo = servo.Servo(pwm_y, min_pulse=500, max_pulse=2500)

# Start centered
current_x = 90.0
current_y = 90.0
x_servo.angle = current_x
y_servo.angle = current_y

# === Joystick analogs ===
x_axis = analogio.AnalogIn(board.A0)  # GP26
y_axis = analogio.AnalogIn(board.A1)  # GP27

# === Helpers ===
def _avg_center(pin, ms=CALIBRATION_MS):
    """Sample a pin for ms and return average value (0..65535)."""
    total = 0
    count = 0
    t_end = time.monotonic() + ms / 1000.0
    while time.monotonic() < t_end:
        total += pin.value
        count += 1
        time.sleep(0.001)
    return total / max(1, count)

def _norm(val, center):
    """
    Normalize raw reading to -1..+1 relative to center.
    Assumes ~16-bit range and small joystick travel.
    """
    # Scale using half-range; clamp to [-1, 1]
    n = (val - center) / 32768.0
    if n > 1: n = 1
    if n < -1: n = -1
    return n

def _step_from_deflection(mag):
    """Return degrees per tick based on deflection magnitude (0..1)."""
    if mag < 0.25:
        return STEP_Q1
    elif mag < 0.50:
        return STEP_Q2
    elif mag < 0.75:
        return STEP_Q3
    else:
        return STEP_Q4

def _apply_latched_axis(norm, latch_dir, current_angle, direction_sign):
    """
    norm: normalized deflection (-1..1) for this axis
    latch_dir: -1, 0, +1 (current latched movement direction)
    current_angle: current servo angle (float)
    direction_sign: +1 or -1 to invert axis if desired
    Returns: (new_angle, new_latch_dir)
    """
    # Apply optional axis reversal
    norm *= direction_sign

    # Inside deadzone? Clear latch and don't move.
    if abs(norm) <= DEADZONE:
        return current_angle, 0

    # Desired direction from stick
    dir_now = 1 if norm > 0 else -1

    # If no latch yet, latch to this direction
    if latch_dir == 0:
        latch_dir = dir_now

    # Only move while pushing in the latched direction
    if dir_now == latch_dir:
        step = _step_from_deflection(abs(norm))
        new_angle = current_angle + step * latch_dir
        # Clamp to 0..180
        if new_angle < 0: new_angle = 0
        if new_angle > 180: new_angle = 180
        return new_angle, latch_dir
    else:
        # Pushing back toward center -> pause until deadzone
        return current_angle, latch_dir

# === Calibrate centers at startup (let the stick sit untouched) ===
print("Calibrating joystick centers...")
x_center = _avg_center(x_axis, CALIBRATION_MS)
y_center = _avg_center(y_axis, CALIBRATION_MS)
print("Centers:", int(x_center), int(y_center))

# Per-axis latch state: -1, 0, +1
x_latch = 0
y_latch = 0

# === Main loop ===
while True:
    # Read and normalize
    x_norm = _norm(x_axis.value, x_center)
    y_norm = _norm(y_axis.value, y_center)

    # Update X (pan)
    current_x, x_latch = _apply_latched_axis(
        x_norm, x_latch, current_x, X_DIR
    )
    x_servo.angle = current_x

    # Update Y (tilt)
    current_y, y_latch = _apply_latched_axis(
        y_norm, y_latch, current_y, Y_DIR
    )
    y_servo.angle = current_y

    time.sleep(LOOP_DELAY) 
