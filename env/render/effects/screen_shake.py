# ─────────────────────────────────────────────────────
# render/effects/screen_shake.py — Screen shake on crash
# ─────────────────────────────────────────────────────

import random
import math


class ScreenShake:
    """Camera screen shake effect triggered on crash."""

    def __init__(self):
        self.active = False
        self._timer = 0.0
        self._duration = 0.6
        self._intensity = 8.0
        self._offset_x = 0
        self._offset_y = 0
        self._rng = random.Random()

    def trigger(self, intensity=8.0, duration=0.6):
        """Start screen shake."""
        self.active = True
        self._timer = 0.0
        self._intensity = intensity
        self._duration = duration

    def update(self, dt=0.05):
        """Update shake offset."""
        if not self.active:
            self._offset_x = 0
            self._offset_y = 0
            return

        self._timer += dt
        if self._timer >= self._duration:
            self.active = False
            self._offset_x = 0
            self._offset_y = 0
            return

        decay = 1.0 - (self._timer / self._duration)
        magnitude = self._intensity * decay

        self._offset_x = int(self._rng.uniform(-magnitude, magnitude))
        self._offset_y = int(self._rng.uniform(-magnitude, magnitude))

    @property
    def offset(self):
        """Current screen offset (x, y) in pixels."""
        return (self._offset_x, self._offset_y)

    def reset(self):
        """Reset shake state."""
        self.active = False
        self._offset_x = 0
        self._offset_y = 0
