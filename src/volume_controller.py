"""
Volume Controller - save, duck/mute, and restore default sink volume via PulseAudio.
"""

import pulsectl

def _volume_to_float(vol_info) -> float:
    """Convert PulseVolumeInfo to normalized 0.0-1.0 (use first channel)."""
    if vol_info is None:
        return 0.0
    vals = getattr(vol_info, "values", None) or [0]
    v = vals[0] if vals else 0
    # Some backends use 0-65535, others already use 0.0-1.0
    if v > 1.0:
        v = v / 65536.0
    return max(0.0, min(1.0, float(v)))


def get_default_sink_volume(pulse: pulsectl.Pulse) -> float:
    """Get current volume of the default sink (0.0-1.0)."""
    sink = pulse.server_info().default_sink_name
    if not sink:
        return 0.5  # fallback
    for s in pulse.sink_list():
        if s.name == sink:
            return _volume_to_float(s.volume)
    return 0.5


def get_default_sink(pulse: pulsectl.Pulse):
    """Return the default sink object or None."""
    name = pulse.server_info().default_sink_name
    if not name:
        return None
    for s in pulse.sink_list():
        if s.name == name:
            return s
    return None


def save_sink_volume(pulse: pulsectl.Pulse) -> float:
    """Save and return current default sink volume (0.0-1.0)."""
    return get_default_sink_volume(pulse)


def apply_duck_or_mute(pulse: pulsectl.Pulse, duck_volume: float, mute_mode: bool) -> None:
    """Set default sink to duck volume or mute."""
    sink = get_default_sink(pulse)
    if not sink:
        return
    if mute_mode:
        pulse.volume_set_all_chans(sink, 0.0)
    else:
        pulse.volume_set_all_chans(sink, max(0.0, min(1.0, float(duck_volume))))


def restore_sink_volume(pulse: pulsectl.Pulse, volume: float) -> None:
    """Restore default sink to a given volume (0.0-1.0). Fallback 0.5 on failure."""
    sink = get_default_sink(pulse)
    if not sink:
        return
    v = max(0.0, min(1.0, float(volume)))
    try:
        pulse.volume_set_all_chans(sink, v)
    except Exception:
        pulse.volume_set_all_chans(sink, 0.5)
