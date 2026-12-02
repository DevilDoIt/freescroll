# freescroll

Smooth freescroll for the **Elecom HUGE PLUS trackball** on Linux (X11/Wayland),
built on Python + `evdev`.

While you hold the freescroll button, the ball's motion becomes a dense
stream of fine wheel events — vertical and horizontal — with a momentum
glide after you stop. It's the "free-spin" feel of a Logitech free-spin
wheel / Magic Mouse, but slower and more controllable for precision work.

Right-click will be currently bound to the Fn3 button, and freescroll 
will be bound to where the original right-click was. 

You can also bind the other function keys on the mouse with Input Remapper.
After installing and running the script, its process will show up as a separate 
device. So, instead of changing a preset for "HUGE PLUS HUGE PLUS,"
you'll be changing a preset for "HUGE PLUS freescroll." Just don't change
the bindings for the Fn3 or right-click, obviously.

## Install

### 1. Get the script

Either clone it:
    git clone https://github.com/DevilDoIt/freescroll.git
    cd freescroll

or hit the green **Code** button → **Download ZIP**, unzip it, and `cd` into the folder.

### 2. Install the dependency
sudo apt install python3-evdev

### 3. Install the script
sudo cp freescroll.py /usr/local/bin/freescroll
sudo chmod +x /usr/local/bin/freescroll
