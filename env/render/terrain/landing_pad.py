# ─────────────────────────────────────────────────────
# render/terrain/landing_pad.py — Landing zone with flags
# ─────────────────────────────────────────────────────
#
# Zone design
# ───────────
#  - zone_radius = 3.0 world units, matching the realistic landing
#    spread (lander spawns at x ∈ [-2, 2] with weak centre nudge).
#  - Two outer flag poles mark the zone edges.
#  - A flat solid ground bar spans the full zone width.
#  - Small "H" cross-bar painted on the ground for a helipad look.
#  - No inner pennants — clean and minimal.

import pygame
import math


class LandingPad:
    """
    Simple two-flag landing zone.

    Visual elements (all world-space, converted through Camera):
      • Flat ground bar spanning ±zone_radius
      • Centre target cross (+)
      • Two outer flag poles with waving triangular flags
    """

    def __init__(self, camera):
        self.camera     = camera
        self._frame     = 0
        self.pad_wx     = 0.0          # world x of pad centre
        self.pad_wy     = 0.0          # world y of pad (ground level = 0)
        # ── Matches realistic landing spread of the lander ──
        self.zone_radius = 4.5         # half-width in world units

    # ─────────────────────────────────────────────────
    def draw(self, surface):
        self._frame += 1
        cam = self.camera

        cx, cy = cam.world_to_screen(self.pad_wx, self.pad_wy)
        zone_px = cam.world_scale(self.zone_radius)   # pixels

        left_x  = cx - zone_px
        right_x = cx + zone_px

        # ── 1. Flat ground bar (solid, full zone width) ──
        bar_h = 3
        pygame.draw.rect(
            surface, (95, 110, 130),
            (left_x, cy - bar_h // 2, right_x - left_x, bar_h)
        )
        # Bright top edge highlight
        pygame.draw.line(surface, (160, 180, 210),
                         (left_x, cy - bar_h // 2),
                         (right_x, cy - bar_h // 2), 1)

        # ── 2. Two outer flag poles ──
        for side in (-1, 1):
            flag_wx = self.pad_wx + side * self.zone_radius
            self._draw_flag(surface, cam, flag_wx, self.pad_wy, side)

    # ─────────────────────────────────────────────────
    def _draw_flag(self, surface, cam, wx, wy, side):
        """Pole + waving triangular flag."""
        bx, by = cam.world_to_screen(wx, wy)

        pole_h   = max(20, cam.world_scale(1.3))
        pole_top = by - pole_h

        # Pole
        pygame.draw.line(surface, (175, 185, 200),
                         (bx, by), (bx, pole_top), 2)
        # Base footing
        base_w = max(4, cam.world_scale(0.14))
        pygame.draw.polygon(surface, (150, 158, 170), [
            (bx, by),
            (bx - base_w, by + 3),
            (bx + base_w, by + 3),
        ])

        # Waving flag body
        wave    = math.sin(self._frame * 0.10 + wx) * 2.5
        flag_w  = max(12, cam.world_scale(0.75))
        flag_h  = max(8, int(pole_h * 0.38))

        flag_pts = [
            (bx,                                          pole_top),
            (bx + side * flag_w  + int(wave),            pole_top + flag_h // 3),
            (bx + side * int(flag_w * 0.8) + int(wave * 0.6), pole_top + flag_h),
            (bx,                                          pole_top + flag_h),
        ]
        pygame.draw.polygon(surface, (210, 50, 40), flag_pts)

        # Highlight stripe on flag
        stripe_pts = [
            (bx,                                                  pole_top + 2),
            (bx + side * int(flag_w * 0.7) + int(wave * 0.8),   pole_top + flag_h // 3),
            (bx + side * int(flag_w * 0.5) + int(wave * 0.5),   pole_top + flag_h // 3 + 3),
            (bx,                                                  pole_top + 5),
        ]
        pygame.draw.polygon(surface, (240, 90, 70), stripe_pts)
