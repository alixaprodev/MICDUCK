# MicDuck – Mic-Aware Audio Ducking

**Music blasting while you're on a call? Voice recording with a backing track of your playlist?** We've been there. You're in a Google Meet, Cursor voice mode, or a quick Loom—and your system audio is still at 100%. Cue the "sorry, I had music on" moment.

**MicDuck** is a small Linux utility that **ducks (lowers) or mutes your system audio when your microphone is in use**, and brings it back when you're done. No more manual mute, no more "hold on, let me turn the music off." It runs in the background, works with PipeWire/PulseAudio, and gives you a tray icon so you can **pause ducking** during meetings (e.g. when you *want* to hear others and not get ducked yourself). Green icon = ducking on, grey = paused. One click.

**Keywords:** Linux audio ducking, auto mute when microphone active, Ubuntu music ducking, PipeWire PulseAudio duck, voice recording no background music, system volume auto lower mic use.

---

## Requirements

- Ubuntu 22.04+ (PipeWire or PulseAudio)
- Python 3.9+
- System tray (GNOME, KDE, XFCE, etc.)

---

## 1. One-time setup (project in this directory)

The project is already in this directory. Install dependencies:

**Note:** Paths in this README and in `systemd/mic-duck.service`, `systemd/mic-duck-tray.desktop`, and `start-tray.sh` are set to `/home/ali/Desktop/projects/MicDuck`. I was lazy and didn’t replace them with `YourName` or a generic placeholder—**edit those paths to match your machine** before copying to `~/.config/systemd/user/` and `~/.config/autostart/`.

```bash
cd /home/ali/Desktop/projects/MicDuck
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Config is read from `~/.config/mic-duck/config.json` if it exists; otherwise defaults from `config/default_config.json` are used.

---

## 2. Run in background (all the time)

Run the daemon and tray in the background so they keep running (no foreground terminal).

**Daemon (ducking):**

```bash
mkdir -p ~/.config/systemd/user
cp /home/ali/Desktop/projects/MicDuck/systemd/mic-duck.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable mic-duck.service
systemctl --user start mic-duck.service
```

**Tray icon (pause/resume) at login:**

```bash
mkdir -p ~/.config/autostart
cp /home/ali/Desktop/projects/MicDuck/systemd/mic-duck-tray.desktop ~/.config/autostart/
```

The tray starts via `start-tray.sh` (waits ~15 s after login so the session and system tray are ready). The icon appears shortly after you log in. If it does not, check `~/.local/share/mic-duck/tray-startup.log` for errors. To show it in the **current session** without logging out, run:

```bash
cd /home/ali/Desktop/projects/MicDuck && .venv/bin/python -m src.tray &
```

Left-click the tray icon to pause or resume ducking. Green = running, grey = paused.

Check daemon status:

```bash
systemctl --user status mic-duck
```

Logs: `~/.local/share/mic-duck/logs.txt`.

---

## Service commands

```bash
systemctl --user status mic-duck
systemctl --user stop mic-duck
systemctl --user start mic-duck
systemctl --user restart mic-duck
```

---

## Config

To change duck/restore levels or timing, copy and edit:

```bash
mkdir -p ~/.config/mic-duck
cp /home/ali/Desktop/projects/MicDuck/config/default_config.json ~/.config/mic-duck/config.json
nano ~/.config/mic-duck/config.json
```

Example: `duck_volume` (e.g. 0.02 = 2%), `restore_volume` (e.g. 0.5 = 50%), `poll_interval_ms`, `restore_delay_ms`, `mute_mode`.

---

## Project layout

```
MicDuck/
├── src/              # main.py (daemon), tray.py (tray icon), ...
├── config/           # default_config.json
├── systemd/          # mic-duck.service, mic-duck-tray.desktop
├── start-tray.sh     # tray startup script (delay + run from project dir)
├── requirements.txt
├── .gitignore
└── README.md
```
