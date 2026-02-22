# ─────────────────────────────────────────────────────
# render/lander/lander_legs.py — Landing legs
# ─────────────────────────────────────────────────────

import pygame
import math


class LanderLegs:
    """Renders landing legs attached to hull."""

    def __init__(self, camera):
        self.camera = camera

    def draw(self, surface, x, y, angle):
        """Draw two landing legs extending from hull bottom."""
        cam = self.camera
        cx, cy = cam.world_to_screen_f(x, y)

        hw = cam.world_scale_f(0.6)
        hh = cam.world_scale_f(0.5)

        cos_a = math.cos(-angle)
        sin_a = math.sin(-angle)

        def rot(lx, ly):
            rx = lx * cos_a - ly * sin_a
            ry = lx * sin_a + ly * cos_a
            return (int(cx + rx), int(cy + ry))

        leg_color = (150, 150, 160)
        pad_color = (200, 200, 210)

        for side in [-1, 1]:
            # Leg attachment point (hull bottom side)
            attach = rot(side * hw * 0.7, hh * 0.8)
            # Leg foot (extends outward and down)
            foot = rot(side * hw * 1.4, hh * 1.3)
            # Strut from mid-hull
            strut_top = rot(side * hw * 0.4, hh * 0.3)

            # Main leg strut
            pygame.draw.line(surface, leg_color, attach, foot, 2)
            # Support strut
            pygame.draw.line(surface, leg_color, strut_top, foot, 1)

            # Foot pad (small circle)
            pad_r = max(2, cam.world_scale(0.08))
            pygame.draw.circle(surface, pad_color, foot, pad_r)
