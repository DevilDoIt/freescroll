# freescroll

Smooth freescroll for the **Elecom HUGE PLUS trackball** on Linux (X11/Wayland),
built on Python + `evdev`.

While you hold the freescroll button, the ball's motion becomes a dense
stream of fine wheel events — vertical and horizontal — with a momentum
glide after you stop. It's the "free-spin" feel of a Logitech free-spin
wheel / Magic Mouse, but slower and more controllable for precision work.

## Install

```bash
sudo apt install python3-evdev
sudo cp freescroll.py /usr/local/bin/freescroll.py
sudo chmod +x /usr/local/bin/freescroll.py
