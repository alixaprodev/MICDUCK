#!/usr/bin/env bash
# Start MicDuck tray after session is ready (used by autostart at login)
PROJECT_DIR="/home/ali/Desktop/projects/MicDuck"
LOG="$HOME/.local/share/mic-duck/tray-startup.log"
mkdir -p "$(dirname "$LOG")"
# Wait for session and system tray to be ready
sleep 15
cd "$PROJECT_DIR" || { echo "$(date): cd failed" >> "$LOG"; exit 1; }
exec "$PROJECT_DIR/.venv/bin/python" -m src.tray 2>> "$LOG"
