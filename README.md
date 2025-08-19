Demo:
[![Watch the video](https://img.youtube.com/vi/Ux2zZDztVCQ/maxresdefault.jpg)](https://youtube.com/shorts/Ux2zZDztVCQ)

I used this with a joystick, two micro-servos, and a pantilt mechanism you can find here:
https://www.thingiverse.com/thing:2467743

I use a raspberry pi pico

Servos are:
x-servo = GP14 
y-servo = GP15

The Joystick is essentially two potentiometers with "snap back" to center. I wrote the code so that the joystick movesments nudge the servos in a particular direction, rather than move & hold to a fixed position.
Servos are wired to:
A0 (x-axis)
A1 (y-axis)
