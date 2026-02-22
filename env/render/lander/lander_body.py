# ─────────────────────────────────────────────────────
# render/lander/lander_body.py — Lander hull rendering
# ─────────────────────────────────────────────────────

import pygame
import math


class LanderBody:
    """Renders the lander hull with rotation and detail."""

    BODY_HALF_W = 0.6   # world units
    BODY_HALF_H = 0.5

    def __init__(self, camera):
        self.camera = camera

    def draw(self, surface, x, y, angle):
        """Draw the lander body at world position with rotation."""
        cam = self.camera
        cx, cy = cam.world_to_screen_f(x, y)

        # Pixel size
        hw = cam.world_scale_f(self.BODY_HALF_W)
        hh = cam.world_scale_f(self.BODY_HALF_H)

        cos_a = math.cos(-angle)
        sin_a = math.sin(-angle)

        def rot(lx, ly):
            rx = lx * cos_a - ly * sin_a
            ry = lx * sin_a + ly * cos_a
            return (cx + rx, cy + ry)

        # Hull polygon (trapezoid shape)
        top_w = hw * 0.6
        hull = [
            rot(-top_w, -hh),         # top-left
            rot(top_w, -hh),           # top-right
            rot(hw, hh * 0.5),         # mid-right
            rot(hw * 0.8, hh),         # bottom-right
            rot(-hw * 0.8, hh),        # bottom-left
            rot(-hw, hh * 0.5),        # mid-left
        ]

        # Hull fill
        pygame.draw.polygon(surface, (170, 175, 185),
                            [(int(p[0]), int(p[1])) for p in hull])
        # Hull outline
        pygame.draw.polygon(surface, (120, 125, 135),
                            [(int(p[0]), int(p[1])) for p in hull], 2)

        # Top highlight strip
        top_strip = [
            rot(-top_w * 0.9, -hh * 0.85),
            rot(top_w * 0.9, -hh * 0.85),
            rot(top_w * 0.7, -hh * 0.5),
            rot(-top_w * 0.7, -hh * 0.5),
        ]
        pygame.draw.polygon(surface, (210, 215, 225),
                            [(int(p[0]), int(p[1])) for p in top_strip])

        # Window (small circle near top)
        win_pos = rot(0, -hh * 0.45)
        win_r = max(2, int(hw * 0.22))
        pygame.draw.circle(surface, (100, 200, 255),
                           (int(win_pos[0]), int(win_pos[1])), win_r)
        # Window reflection
        ref_pos = rot(-win_r * 0.3, -hh * 0.45 - win_r * 0.3)
        ref_r = max(1, win_r // 3)
        pygame.draw.circle(surface, (180, 230, 255),
                           (int(ref_pos[0]), int(ref_pos[1])), ref_r)

        # Side accent stripes
        for side in [-1, 1]:
            stripe_top = rot(side * hw * 0.55, hh * 0.0)
            stripe_bot = rot(side * hw * 0.65, hh * 0.6)
            pygame.draw.line(surface, (60, 140, 220),
                             (int(stripe_top[0]), int(stripe_top[1])),
                             (int(stripe_bot[0]), int(stripe_bot[1])), 2)

        # Nozzle (bottom center)
        noz_l = rot(-hw * 0.25, hh)
        noz_r = rot(hw * 0.25, hh)
        noz_bl = rot(-hw * 0.18, hh + hh * 0.25)
        noz_br = rot(hw * 0.18, hh + hh * 0.25)
        nozzle = [noz_l, noz_r, noz_br, noz_bl]
        pygame.draw.polygon(surface, (100, 100, 110),
                            [(int(p[0]), int(p[1])) for p in nozzle])
