# ─────────────────────────────────────────────────────
# render/effects/landing_glow.py — Soft glow effect on successful landing
# ─────────────────────────────────────────────────────

import pygame
import math


class LandingGlow:
    """Pulsing green glow effect for successful landing."""

    def __init__(self, camera):
        self.camera = camera
        self.active = False
        self._timer = 0.0
        self._duration = 2.5
        self._pos = (0, 0)

    def trigger(self, x, y):
        """Start landing glow at position."""
        self.active = True
        self._timer = 0.0
        self._pos = (x, y)

    def update(self, dt=0.05):
        """Update glow animation."""
        if not self.active:
            return
        self._timer += dt
        if self._timer >= self._duration:
            self.active = False

    def draw(self, surface):
        """Draw pulsing landing glow."""
        if not self.active:
            return

        cam = self.camera
        sx, sy = cam.world_to_screen(*self._pos)

        # Fade out over duration
        fade = 1.0 - (self._timer / self._duration)
        pulse = 0.6 + 0.4 * math.sin(self._timer * 6.0)

        for i, (r_mult, alpha_base) in enumerate([
            (3.0, 15), (2.0, 30), (1.2, 50)
        ]):
            radius = max(5, int(cam.world_scale_f(1.5 * r_mult * pulse)))
            alpha = int(alpha_base * fade)
            if alpha <= 2:
                continue

            glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (100, 255, 150, alpha),
                               (radius, radius), radius)
            surface.blit(glow, (sx - radius, sy - radius))

    def reset(self):
        """Reset glow state."""
        self.active = False
