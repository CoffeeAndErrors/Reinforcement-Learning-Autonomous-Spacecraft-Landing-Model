# ─────────────────────────────────────────────────────
# render/terrain/craters.py — Procedural crater generation
# ─────────────────────────────────────────────────────

import pygame
import random
import math


class Craters:
    """Procedurally generated craters on moon surface."""

    def __init__(self, screen_w, screen_h, camera):
        self.camera = camera

        # Pre-generate crater data (avoid landing zone)
        rng = random.Random(77)
        self.craters = []
        for _ in range(18):
            wx = rng.uniform(-14, 14)
            # Skip landing zone
            if abs(wx) < 3.0:
                continue
            wy = rng.uniform(-0.5, 0.3)
            radius = rng.uniform(0.3, 1.2)
            depth = rng.uniform(0.3, 0.7)
            self.craters.append({
                'wx': wx, 'wy': wy,
                'radius': radius, 'depth': depth
            })

        # Pre-render
        self._surface = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
        self._render_craters()

    def _render_craters(self):
        """Render all craters to cached surface."""
        self._surface.fill((0, 0, 0, 0))

        for c in self.craters:
            sx, sy = self.camera.world_to_screen(c['wx'], c['wy'])
            r = self.camera.world_scale(c['radius'])
            if r < 3:
                r = 3

            # Crater shadow (inner)
            inner_color = (90, 85, 78, 120)
            pygame.draw.ellipse(self._surface, inner_color,
                                (sx - r, sy - r // 2, r * 2, r))

            # Crater rim (highlight on top edge)
            rim_color = (160, 155, 145, 100)
            pygame.draw.arc(self._surface, rim_color,
                            (sx - r - 1, sy - r // 2 - 1, r * 2 + 2, r + 2),
                            math.pi * 0.1, math.pi * 0.9, 2)

    def draw(self, surface):
        """Draw craters."""
        surface.blit(self._surface, (0, 0))
