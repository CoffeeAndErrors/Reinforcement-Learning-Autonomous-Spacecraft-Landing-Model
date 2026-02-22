# ─────────────────────────────────────────────────────
# render/background/starfield.py — Procedural starfield
# ─────────────────────────────────────────────────────

import pygame
import random


class Starfield:
    """Pre-rendered starfield with twinkling effect."""

    def __init__(self, screen_w, screen_h, num_stars=220):
        self.screen_w = screen_w
        self.screen_h = screen_h

        # Pre-generate star positions, sizes, and base brightness
        rng = random.Random(42)
        self.stars = []
        for _ in range(num_stars):
            x = rng.randint(0, screen_w)
            y = rng.randint(0, screen_h)
            size = rng.choice([1, 1, 1, 1, 2, 2, 3])
            brightness = rng.randint(120, 255)
            twinkle_speed = rng.uniform(0.01, 0.05)
            twinkle_phase = rng.uniform(0, 6.28)
            color_type = rng.choice(['white', 'white', 'white', 'warm', 'blue'])
            self.stars.append({
                'x': x, 'y': y, 'size': size,
                'brightness': brightness,
                'twinkle_speed': twinkle_speed,
                'twinkle_phase': twinkle_phase,
                'color_type': color_type,
            })

        # Pre-render static base layer
        self._base_surface = pygame.Surface((screen_w, screen_h)).convert()
        self._base_surface.fill((5, 5, 15))

        self._frame = 0

    def draw(self, surface):
        """Draw starfield with subtle twinkling."""
        surface.blit(self._base_surface, (0, 0))

        self._frame += 1
        import math

        for star in self.stars:
            phase = star['twinkle_phase'] + self._frame * star['twinkle_speed']
            flicker = 0.7 + 0.3 * math.sin(phase)
            b = int(star['brightness'] * flicker)
            b = max(60, min(255, b))

            if star['color_type'] == 'warm':
                color = (b, int(b * 0.85), int(b * 0.7))
            elif star['color_type'] == 'blue':
                color = (int(b * 0.75), int(b * 0.85), b)
            else:
                color = (b, b, int(b * 0.98))

            if star['size'] <= 1:
                surface.set_at((star['x'], star['y']), color)
            else:
                pygame.draw.circle(surface, color,
                                   (star['x'], star['y']),
                                   star['size'])
