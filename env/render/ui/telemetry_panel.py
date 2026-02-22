# ─────────────────────────────────────────────────────
# render/ui/telemetry_panel.py — Extended telemetry (optional)
# ─────────────────────────────────────────────────────

import pygame
import math


class TelemetryPanel:
    """Optional extended telemetry panel for debugging.
    Shows real-time speed vector and descent rate indicator."""

    def __init__(self, screen_w, screen_h):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self._font = None

    def _init_fonts(self):
        if self._font is None:
            pygame.font.init()
            self._font = pygame.font.SysFont('Consolas', 12)

    def draw(self, surface, state):
        """Draw velocity vector indicator and descent rate bar."""
        self._init_fonts()

        x, y, vx, vy, angle, ang_vel, fuel = state

        # ── Velocity vector indicator (bottom-left) ──
        ind_x, ind_y = 60, self.screen_h - 70
        ind_r = 30

        # Background circle
        ind_surf = pygame.Surface((ind_r * 2 + 4, ind_r * 2 + 4),
                                   pygame.SRCALPHA)
        pygame.draw.circle(ind_surf, (15, 15, 30, 140),
                           (ind_r + 2, ind_r + 2), ind_r + 2)
        pygame.draw.circle(ind_surf, (60, 65, 80),
                           (ind_r + 2, ind_r + 2), ind_r + 2, 1)
        surface.blit(ind_surf, (ind_x - ind_r - 2, ind_y - ind_r - 2))

        # Cross-hairs
        pygame.draw.line(surface, (50, 55, 65),
                         (ind_x - ind_r, ind_y), (ind_x + ind_r, ind_y), 1)
        pygame.draw.line(surface, (50, 55, 65),
                         (ind_x, ind_y - ind_r), (ind_x, ind_y + ind_r), 1)

        # Velocity arrow (clamped to indicator radius)
        speed = math.sqrt(vx ** 2 + vy ** 2)
        max_display = 5.0
        scale = min(1.0, speed / max_display) * ind_r * 0.8
        if speed > 0.01:
            nvx = vx / speed * scale
            nvy = -vy / speed * scale   # flip Y for screen
            end_x = int(ind_x + nvx)
            end_y = int(ind_y + nvy)

            # Color based on speed
            if speed < 1.5:
                vec_color = (80, 220, 120)
            elif speed < 3.5:
                vec_color = (220, 200, 60)
            else:
                vec_color = (255, 80, 60)

            pygame.draw.line(surface, vec_color,
                             (ind_x, ind_y), (end_x, end_y), 2)
            pygame.draw.circle(surface, vec_color, (end_x, end_y), 3)

        # Speed label
        speed_text = self._font.render(f"SPD {speed:.1f}", True, (200, 210, 220))
        surface.blit(speed_text, (ind_x - 22, ind_y + ind_r + 6))
