#!/usr/bin/env python3
"""freescroll — SMOOTH scroll for the HUGE PLUS trackball.

  Hold freescroll button:  ball Y = vertical scroll, ball X = horizontal scroll,
                           pointer frozen, momentum glide on release
  Task button             :  right-click
  Smooth via high-frequency fine wheel events + optional inertia.
"""
import glob
import time
import sys

try:
    from evdev import InputDevice, UInput, ecodes
except ImportError:
    sys.exit("evdev not found —  sudo apt install python3-evdev")

# ── Tuning ─────────────────────────────────────────────────
SCROLL_DIV    = 50.0    # ball-ticks per wheel click (lower = faster)
HSCROLL_DIV   = 50.0
FRAME_MS      = 1      # emission frame length (8 ms = 125 fps)
INERTIA       = True   # free-spin glide when you stop rolling
INERTIA_DECAY = 0.50   # velocity kept after 1s (lower = shorter glide)
INERTIA_MIN   = 0.0   # min velocity (ticks/s) to start gliding
NOISE_GATE    = 1      # ignore frame deltas smaller than this
INVERT_VSCROLL = True
INVERT_HSCROLL = False
# ───────────────────────────────────────────────────────────

class Axis:
    """One scroll axis: accumulates ball ticks, emits smooth wheel events."""
    def __init__(self, wheel_code, div, invert):
        self.wheel = wheel_code
        self.div = div
        self.invert = invert
        self.acc = 0.0      # raw ball ticks since last frame
        self.v = 0.0        # velocity, ticks/s (EMA)
        self.rem = 0.0      # fractional wheel-click carryover
        self.last = 0.0     # last emission time

    def add(self, delta):
        self.acc += delta

    def reset(self):
        self.acc = 0.0
        self.v = 0.0
        self.rem = 0.0
        self.last = 0.0

    def tick(self, now, fwd):
        if self.last == 0.0:
            self.last = now
            return
        dt = now - self.last
        if dt <= 0:
            return
        self.last = now

        d = self.acc
        self.acc = 0.0
        if abs(d) < NOISE_GATE:
            d = 0.0

        if d:
            # live scrolling: track velocity for inertia
            self.v = 0.6 * self.v + 0.4 * (d / dt)
            out = d
        elif INERTIA and abs(self.v) >= INERTIA_MIN:
            # gliding: decay velocity
            out = self.v * dt
            self.v *= INERTIA_DECAY ** dt
            if abs(self.v) < INERTIA_MIN:
                self.v = 0.0
        else:
            self.v = 0.0
            return

        self.rem += out / self.div
        clicks = int(self.rem // 1)
        self.rem -= clicks
        if not clicks:
            return
        step = 1 if clicks > 0 else -1
        if self.invert:
            step = -step
        for _ in range(abs(clicks)):
            fwd(ecodes.EV_REL, self.wheel, step)


def find_source():
    for path in sorted(glob.glob('/dev/input/event*')):
        try:
            d = InputDevice(path)
        except Exception:
            continue
        caps = d.capabilities()
        if (ecodes.REL_Y in caps.get(ecodes.EV_REL, set())
                and ecodes.BTN_RIGHT in caps.get(ecodes.EV_KEY, set())):
            return d
    return None


def main():
    src = find_source()
    if not src:
        sys.exit("HUGE PLUS trackball not found.")

    events = {}
    for ev_type, codes in src.capabilities().items():
        if ev_type in (ecodes.EV_KEY, ecodes.EV_REL, ecodes.EV_ABS):
            events[ev_type] = list(codes)
    for code in (ecodes.REL_WHEEL, ecodes.REL_HWHEEL):
        if code not in events.get(ecodes.EV_REL, []):
            events.setdefault(ecodes.EV_REL, []).append(code)

    ui = UInput(events=events, name="HUGE PLUS freescroll")

    vaxis = Axis(ecodes.REL_WHEEL, SCROLL_DIV, INVERT_VSCROLL)
    haxis = Axis(ecodes.REL_HWHEEL, HSCROLL_DIV, INVERT_HSCROLL)

    print(f"Source  : {src.name}  ({src.path})")
    print(f"Virtual : {ui.name}  (fd={ui.fd})")
    print("  Hold freescroll button + roll = smooth scroll (pointer frozen)")
    print("  Task button = right-click    Ctrl+C to stop\n")

    def fwd(etype, code, value):
        ui.write(etype, code, value)
        ui.syn()

    src.grab()
    scrolling = False
    frame = FRAME_MS / 1000.0
    last_frame = 0.0

    try:
        for ev in src.read_loop():

            if ev.type == ecodes.EV_KEY and ev.code == ecodes.BTN_TASK:
                fwd(ecodes.EV_KEY, ecodes.BTN_RIGHT, ev.value)
                continue

            if ev.type == ecodes.EV_KEY and ev.code == ecodes.BTN_RIGHT:
                scrolling = bool(ev.value)
                if scrolling:
                    vaxis.reset()
                    haxis.reset()
                    last_frame = 0.0
                continue

            if scrolling and ev.type == ecodes.EV_REL:
                if ev.code == ecodes.REL_Y:
                    vaxis.add(ev.value)
                elif ev.code == ecodes.REL_X:
                    haxis.add(ev.value)
                continue

            fwd(ev.type, ev.code, ev.value)

            # emit on a steady frame clock (loop ticks fast enough even at rest)
            now = time.monotonic()
            if now - last_frame >= frame:
                last_frame = now
                if scrolling:
                    vaxis.tick(now, fwd)
                    haxis.tick(now, fwd)

    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        src.ungrab()


if __name__ == "__main__":
    main()
