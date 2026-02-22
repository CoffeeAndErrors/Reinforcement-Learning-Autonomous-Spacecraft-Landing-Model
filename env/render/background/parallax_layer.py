# ─────────────────────────────────────────────────────
# render/background/parallax_layer.py — Parallax scrolling layers
# ─────────────────────────────────────────────────────

import pygame
import random
import math


class ParallaxLayer:
    """Distant mountain/hill silhouette layer with parallax scrolling."""

    def __init__(self, screen_w, screen_h, parallax_factor=0.15,
                 base_y_ratio=0.78, amplitude=30, color=(35, 33, 40)):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.parallax_factor = parallax_factor
        self.color = color

        self._surface = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
        self._generate_silhouette(base_y_ratio, amplitude)

    def _generate_silhouette(self, base_y_ratio, amplitude):
        """Generate a procedural mountain silhouette."""
        rng = random.Random(123)
        base_y = int(self.screen_h * base_y_ratio)
        points = [(0, self.screen_h)]

        num_points = 60
        for i in range(num_points + 1):
            x = int(i * self.screen_w / num_points)
            # Multi-octave noise for natural-looking hills
            y = base_y
            y -= int(amplitude * math.sin(i * 0.15 + 1.0))
            y -= int(amplitude * 0.4 * math.sin(i * 0.35 + 2.5))
            y -= int(amplitude * 0.15 * math.sin(i * 0.8 + 0.7))
            y += rng.randint(-3, 3)
            points.append((x, y))

        points.append((self.screen_w, self.screen_h))
        pygame.draw.polygon(self._surface, self.color, points)

    def draw(self, surface, camera_offset_y=0.0):
        """Draw with parallax offset."""
        offset = int(camera_offset_y * self.parallax_factor * 30)
        surface.blit(self._surface, (0, offset))
