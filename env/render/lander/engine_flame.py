# ─────────────────────────────────────────────────────
# render/lander/engine_flame.py — Main engine flame rendering
# ─────────────────────────────────────────────────────

import pygame
import math
import random


class EngineFlame:
    """Animated main engine flame with gradient layers."""

    def __init__(self, camera):
        self.camera = camera
        self._rng = random.Random()
        self._frame = 0

    def draw(self, surface, x, y, angle, thrust_active):
        """Draw engine flame below nozzle when thrusting."""
        if not thrust_active:
            return

        self._frame += 1
        cam = self.camera
        cx, cy = cam.world_to_screen_f(x, y)
        hh = cam.world_scale_f(0.5)

        cos_a = math.cos(-angle)
        sin_a = math.sin(-angle)

        def rot(lx, ly):
            rx = lx * cos_a - ly * sin_a
            ry = lx * sin_a + ly * cos_a
            return (cx + rx, cy + ry)

        # Flame flicker
        flicker = 0.85 + 0.3 * math.sin(self._frame * 0.6)
        jitter_x = self._rng.uniform(-0.03, 0.03)

        # Flame layers (from outer to inner for proper blending)
        flame_layers = [
            # (half_width, length, color, alpha)
            (0.22, 1.8 * flicker, (255, 60, 10), 100),
            (0.16, 1.5 * flicker, (255, 120, 20), 140),
            (0.11, 1.2 * flicker, (255, 200, 60), 180),
            (0.06, 0.9 * flicker, (255, 255, 240), 220),
        ]

        nozzle_y = hh + cam.world_scale_f(0.12)

        for half_w, length, color, alpha in flame_layers:
            fw = cam.world_scale_f(half_w)
            fl = cam.world_scale_f(length)

            # Triangle points
            p_left = rot(jitter_x - half_w, 0.5 + 0.13)
            p_right = rot(jitter_x + half_w, 0.5 + 0.13)
            p_tip = rot(jitter_x, 0.5 + 0.13 + length)

            points = [
                (int(p_left[0]), int(p_left[1])),
                (int(p_right[0]), int(p_right[1])),
                (int(p_tip[0]), int(p_tip[1])),
            ]

            # Draw with alpha blending
            flame_surf = pygame.Surface((cam.screen_w, cam.screen_h),
                                        pygame.SRCALPHA)
            pygame.draw.polygon(flame_surf, (*color, alpha), points)
            surface.blit(flame_surf, (0, 0))

        # Core glow at nozzle
        glow_pos = rot(0, 0.5 + 0.13)
        glow_r = max(3, int(cam.world_scale_f(0.15)))
        glow_surf = pygame.Surface((glow_r * 4, glow_r * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 255, 200, 80),
                           (glow_r * 2, glow_r * 2), glow_r * 2)
        pygame.draw.circle(glow_surf, (255, 255, 240, 160),
                           (glow_r * 2, glow_r * 2), glow_r)
        surface.blit(glow_surf,
                     (int(glow_pos[0]) - glow_r * 2,
                      int(glow_pos[1]) - glow_r * 2))
