# ─────────────────────────────────────────────────────
# render/lander/shadow.py — Dynamic shadow under lander
# ─────────────────────────────────────────────────────

import pygame


class Shadow:
    """Dynamic shadow projected onto the ground below the lander."""

    def __init__(self, camera):
        self.camera = camera

    def draw(self, surface, x, y):
        """Draw an elliptical shadow on the ground. Size/opacity varies with altitude."""
        if y <= 0:
            return

        cam = self.camera

        # Shadow position on ground
        sx, sy = cam.world_to_screen(x, 0.02)

        # Shadow size shrinks and becomes sharper as lander descends
        max_altitude = 16.0
        altitude_ratio = min(1.0, y / max_altitude)

        # Width scales with altitude (wider when higher = more diffuse)
        base_w = cam.world_scale_f(0.8)
        shadow_w = int(base_w * (1.0 + altitude_ratio * 0.6))
        shadow_h = max(2, int(shadow_w * 0.2))

        # Alpha decreases with altitude
        alpha = int(80 * (1.0 - altitude_ratio * 0.7))
        if alpha <= 5:
            return

        shadow_surf = pygame.Surface((shadow_w * 2, shadow_h * 2),
                                      pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (30, 28, 25, alpha),
                            (0, 0, shadow_w * 2, shadow_h * 2))
        surface.blit(shadow_surf, (sx - shadow_w, sy - shadow_h))
