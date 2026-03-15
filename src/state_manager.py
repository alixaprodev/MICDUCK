"""
State Manager - simple state machine: Mic Inactive <-> Mic Active -> Restore Volume.
No saved volume: restore always uses the configured restore_volume (e.g. 50%).
"""

from enum import Enum


class DuckState(Enum):
    MIC_INACTIVE = "mic_inactive"
    MIC_ACTIVE = "mic_active"
    RESTORING = "restoring"


class StateManager:
    def __init__(self, restore_delay_ms: int = 200):
        self.state = DuckState.MIC_INACTIVE
        self.restore_delay_ms = max(0, restore_delay_ms)
        self._restore_after_ticks: int = 0

    def _ticks_for_delay(self, poll_interval_ms: int) -> int:
        if self.restore_delay_ms <= 0 or poll_interval_ms <= 0:
            return 1
        return max(1, (self.restore_delay_ms + poll_interval_ms - 1) // poll_interval_ms)

    def update(self, mic_active: bool, poll_interval_ms: int) -> tuple[DuckState, bool, bool]:
        """
        Update state from current mic activity.
        Returns (new_state, should_duck_now, should_restore_now).
        Restore always means "set volume to configured restore_volume" (e.g. 50%).
        """
        if mic_active:
            if self.state == DuckState.MIC_INACTIVE:
                self.state = DuckState.MIC_ACTIVE
                return DuckState.MIC_ACTIVE, True, False
            return self.state, False, False  # already ducked
        else:
            if self.state == DuckState.MIC_ACTIVE:
                self.state = DuckState.RESTORING
                self._restore_after_ticks = self._ticks_for_delay(poll_interval_ms)
                return DuckState.RESTORING, False, False
            if self.state == DuckState.RESTORING:
                self._restore_after_ticks -= 1
                if self._restore_after_ticks <= 0:
                    self.state = DuckState.MIC_INACTIVE
                    return DuckState.MIC_INACTIVE, False, True
            return self.state, False, False
