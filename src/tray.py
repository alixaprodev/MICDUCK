#!/usr/bin/env python3
"""
MicDuck system tray icon - pause/resume ducking from the top bar.
Use when you're in a meeting (e.g. Google Meet) and don't want volume ducking.
On Linux: if the tray backend has no menu (XOrg), left-click toggles Pause/Resume.
"""

import os
import sys

# Prefer GTK backend on Linux so the dropdown menu works (needs PyGObject/gi)
if sys.platform == "linux":
    try:
        import gi  # noqa: F401
        os.environ.setdefault("PYSTRAY_BACKEND", "gtk")
    except ImportError:
        pass

# Path shared with daemon: when this file exists, daemon is paused
CONFIG_DIR = os.path.expanduser("~/.config/mic-duck")
PAUSED_FILE = os.path.join(CONFIG_DIR, "paused")


def is_paused() -> bool:
    return os.path.isfile(PAUSED_FILE)


def set_paused(paused: bool) -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)
    if paused:
        with open(PAUSED_FILE, "w") as f:
            f.write("1")
    else:
        try:
            os.remove(PAUSED_FILE)
        except FileNotFoundError:
            pass


def make_icon_image(running: bool):
    """Draw a small tray icon: green = running, grey = paused."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if running:
        color = (0, 180, 80, 255)   # green
    else:
        color = (120, 120, 120, 255)  # grey
    margin = 8
    d.ellipse([margin, margin, size - margin, size - margin], fill=color, outline=(255, 255, 255, 200))
    return img


def _update_icon_appearance(icon, paused: bool):
    """Update icon image and tooltip to match paused state."""
    icon.icon = make_icon_image(not paused)
    icon.title = "MicDuck (paused)" if paused else "MicDuck (running)"


def main():
    try:
        import pystray
    except ImportError:
        print("Install tray dependencies: pip install pystray Pillow", file=sys.stderr)
        sys.exit(1)

    has_menu = getattr(pystray.Icon, "HAS_MENU", True)

    def _noop(icon, item):
        pass

    def on_pause(icon, item):
        set_paused(True)
        _update_icon_appearance(icon, True)

    def on_resume(icon, item):
        set_paused(False)
        _update_icon_appearance(icon, False)

    def on_toggle(icon, item):
        """Single action for backends without menu: left-click toggles."""
        paused = is_paused()
        set_paused(not paused)
        _update_icon_appearance(icon, not paused)

    def on_quit(icon, item):
        icon.stop()

    os.makedirs(CONFIG_DIR, exist_ok=True)
    paused = is_paused()
    image = make_icon_image(not paused)
    if image is None:
        print("Pillow required for tray icon", file=sys.stderr)
        sys.exit(1)

    if has_menu:
        # Full dropdown: Status, Pause, Resume, Quit
        def make_menu():
            p = is_paused()
            status_text = "Status: Paused" if p else "Status: Running"
            return (
                pystray.MenuItem(status_text, _noop, enabled=False),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Pause MicDuck", on_pause, enabled=not p),
                pystray.MenuItem("Resume MicDuck", on_resume, enabled=p),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Quit", on_quit),
            )
        menu = pystray.Menu(make_menu)
    else:
        # No menu (e.g. XOrg): left-click = toggle, right-click may show simple menu
        menu = pystray.Menu(
            pystray.MenuItem("Pause / Resume", on_toggle, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", on_quit),
        )

    title = "MicDuck (paused)" if paused else "MicDuck (running)"
    icon = pystray.Icon("micduck", image, title, menu)
    icon.run()


if __name__ == "__main__":
    main()
