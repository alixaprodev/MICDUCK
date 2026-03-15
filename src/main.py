#!/usr/bin/env python3
"""
MicDuck - Mic-aware audio ducking. Main entry point.
Runs a polling loop: when mic is active, duck/mute system volume; when inactive, restore.
"""

import json
import logging
import os
import signal
import sys
import time

import pulsectl

from . import mic_detector
from . import state_manager
from . import volume_controller


CONFIG_DIR = os.path.expanduser("~/.config/mic-duck")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
PAUSED_FILE = os.path.join(CONFIG_DIR, "paused")
DEFAULT_CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "config",
    "default_config.json",
)
LOG_DIR = os.path.expanduser("~/.local/share/mic-duck")
LOG_FILE = os.path.join(LOG_DIR, "logs.txt")


def setup_logging() -> logging.Logger:
    os.makedirs(LOG_DIR, exist_ok=True)
    log = logging.getLogger("mic-duck")
    log.setLevel(logging.INFO)
    if not log.handlers:
        fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
        fh.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        log.addHandler(fh)
    return log


def load_config() -> dict:
    if os.path.isfile(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    if os.path.isfile(DEFAULT_CONFIG_PATH):
        with open(DEFAULT_CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "duck_volume": 0.02,
        "restore_volume": 0.5,
        "mute_mode": False,
        "poll_interval_ms": 300,
        "restore_delay_ms": 200,
    }


def run(log: logging.Logger, config: dict) -> None:
    poll_ms = max(200, min(1000, int(config.get("poll_interval_ms", 300))))
    restore_delay_ms = max(0, int(config.get("restore_delay_ms", 200)))
    duck_volume = max(0.0, min(1.0, float(config.get("duck_volume", 0.02))))
    restore_volume = max(0.0, min(1.0, float(config.get("restore_volume", 0.5))))
    mute_mode = bool(config.get("mute_mode", False))

    sm = state_manager.StateManager(restore_delay_ms=restore_delay_ms)
    poll_interval_sec = poll_ms / 1000.0

    while True:
        try:
            with pulsectl.Pulse("mic-duck") as pulse:
                log.info("connected to audio backend")
                while True:
                    try:
                        mic_active = mic_detector.is_microphone_active(pulse)
                    except (pulsectl.PulseError, pulsectl.PulseDisconnected, OSError):
                        break

                    # When paused (e.g. during Google Meet), do not change volume
                    try:
                        paused = os.path.isfile(PAUSED_FILE)
                    except OSError:
                        paused = False
                    if paused:
                        time.sleep(poll_interval_sec)
                        continue

                    state, should_duck, should_restore = sm.update(
                        mic_active, poll_ms
                    )

                    if should_duck:
                        try:
                            volume_controller.apply_duck_or_mute(
                                pulse, duck_volume, mute_mode
                            )
                            log.info("microphone active - volume ducked to %s%%", int(duck_volume * 100))
                        except (pulsectl.PulseError, OSError) as e:
                            log.warning("duck failed: %s", e)
                    if should_restore:
                        try:
                            volume_controller.restore_sink_volume(
                                pulse, restore_volume
                            )
                            log.info("microphone inactive - volume restored to %s%%", int(restore_volume * 100))
                        except (pulsectl.PulseError, OSError) as e:
                            log.warning("restore failed: %s", e)

                    time.sleep(poll_interval_sec)
        except pulsectl.PulseDisconnected:
            log.warning("audio backend disconnected, reconnecting in 2s")
            time.sleep(2)
        except pulsectl.PulseError as e:
            log.warning("pulse error: %s, reconnecting in 2s", e)
            time.sleep(2)
        except KeyboardInterrupt:
            log.info("stopped by user")
            raise SystemExit(0)


def main() -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)
    log = setup_logging()
    config = load_config()
    log.info("mic-duck starting (poll=%sms)", config.get("poll_interval_ms", 300))

    def sighandler(_sig, _frame):
        log.info("stopped by signal")
        sys.exit(0)

    signal.signal(signal.SIGTERM, sighandler)
    signal.signal(signal.SIGINT, sighandler)

    run(log, config)


if __name__ == "__main__":
    main()
