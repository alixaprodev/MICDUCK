"""
Mic Activity Detector - monitors PulseAudio source output streams.
When any application is recording (source_output exists), the mic is considered active.
"""

import pulsectl


def is_microphone_active(pulse: pulsectl.Pulse) -> bool:
    """
    Check if the microphone is in use by detecting active source output streams.
    Source outputs appear when applications are recording from a source (mic).
    """
    try:
        outputs = pulse.source_output_list()
        return len(outputs) > 0
    except (pulsectl.PulseError, pulsectl.PulseDisconnected, OSError):
        raise
