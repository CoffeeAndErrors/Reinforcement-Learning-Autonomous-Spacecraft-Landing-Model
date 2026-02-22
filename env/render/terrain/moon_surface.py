# ─────────────────────────────────────────────────────
# render/terrain/moon_surface.py — Moon terrain rendering
# ─────────────────────────────────────────────────────

import pygame
import math
import random


class MoonSurface:
    """Procedurally generated moon surface with gradient shading."""

    def __init__(self, screen_w, screen_h, camera):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.camera = camera

        # Pre-render the terrain surface
        self._surface = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
        self._generate()

    def _generate(self):
        """Generate the moon surface terrain."""
        rng = random.Random(99)

        # Ground line: gentle undulations
        num_points = 120
        ground_points = []
        for i in range(num_points + 1):
            wx = -15.0 + i * 30.0 / num_points
            # Flat near center (landing zone), undulating elsewhere
            dist_from_center = abs(wx)
            if dist_from_center < 2.5:
                wy = 0.0
            else:
                wy = 0.15 * math.sin(wx * 0.5) + 0.08 * math.sin(wx * 1.3 + 1.0)
                wy += rng.uniform(-0.04, 0.04)
                wy *= min(1.0, (dist_from_center - 2.5) / 2.0)
            ground_points.append((wx, wy))

        self._ground_points = ground_points
        self._regenerate_surface()

    def _regenerate_surface(self):
        """Render the terrain to the cached surface."""
        self._surface.fill((0, 0, 0, 0))

        # Convert world points to screen
        screen_points = []
        for wx, wy in self._ground_points:
            sx, sy = self.camera.world_to_screen(wx, wy)
            screen_points.append((sx, sy))

        # Build filled polygon — extend well below screen
        polygon = list(screen_points)
        polygon.append((self.screen_w + 10, self.screen_h + 100))
        polygon.append((-10, self.screen_h + 100))

        # Main surface color
        pygame.draw.polygon(self._surface, (140, 135, 125), polygon)

        # Darker bottom gradient
        for i in range(20):
            alpha_rect = pygame.Surface((self.screen_w, 4), pygame.SRCALPHA)
            darkness = int(40 * (i / 20.0))
            alpha_rect.fill((0, 0, 0, darkness))
            y_pos = self.screen_h - 20 + i
            if 0 <= y_pos < self.screen_h:
                self._surface.blit(alpha_rect, (0, y_pos))

        # Surface line highlight
        if len(screen_points) >= 2:
            pygame.draw.lines(self._surface, (180, 175, 165),
                              False, screen_points, 2)

    def draw(self, surface):
        """Draw the moon surface."""
        surface.blit(self._surface, (0, 0))
