# ─────────────────────────────────────────────────────
# render/ui/hud.py — Heads-up display overlay
# ─────────────────────────────────────────────────────

import pygame
import math


class HUD:
    """Clean HUD overlay showing velocity, fuel, angle, altitude."""

    def __init__(self, screen_w, screen_h):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self._font = None
        self._font_small = None
        self._font_status = None

    def _init_fonts(self):
        """Lazy-init fonts (pygame must be initialized first)."""
        if self._font is None:
            pygame.font.init()
            self._font = pygame.font.SysFont('Consolas', 16)
            self._font_small = pygame.font.SysFont('Consolas', 13)
            self._font_status = pygame.font.SysFont('Consolas', 28, bold=True)

    def draw(self, surface, state, status=None):
        """Draw HUD overlay."""
        self._init_fonts()

        x, y, vx, vy, angle, ang_vel, fuel = state

        # ── Left panel: telemetry ──
        panel_w, panel_h = 180, 155
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((15, 15, 30, 160))
        pygame.draw.rect(panel, (60, 65, 80), (0, 0, panel_w, panel_h), 1)

        lines = [
            ("ALT", f"{y:.1f} m"),
            ("VEL-X", f"{vx:+.2f} m/s"),
            ("VEL-Y", f"{vy:+.2f} m/s"),
            ("ANGLE", f"{math.degrees(angle):+.1f}°"),
            ("ANG-V", f"{ang_vel:+.2f} r/s"),
        ]

        yy = 8
        for label, value in lines:
            label_surf = self._font_small.render(label, True, (200, 210, 220))
            val_surf = self._font.render(value, True, (255, 255, 255))
            panel.blit(label_surf, (8, yy))
            panel.blit(val_surf, (70, yy - 1))
            yy += 25

        surface.blit(panel, (12, 12))

        # ── Fuel bar (right side) ──
        self._draw_fuel_bar(surface, fuel)

        # ── Status message ──
        if status == "Landed":
            self._draw_status(surface, "LANDED", (80, 255, 120))
        elif status == "Crashed":
            self._draw_status(surface, "CRASHED", (255, 80, 60))

    def _draw_fuel_bar(self, surface, fuel):
        """Draw vertical fuel bar on the right side."""
        bar_x = self.screen_w - 40
        bar_y = 20
        bar_w = 18
        bar_h = 140

        # Background
        bg_rect = pygame.Rect(bar_x - 2, bar_y - 2, bar_w + 4, bar_h + 4)
        bg_surf = pygame.Surface((bar_w + 4, bar_h + 4), pygame.SRCALPHA)
        bg_surf.fill((15, 15, 30, 160))
        pygame.draw.rect(bg_surf, (60, 65, 80), (0, 0, bar_w + 4, bar_h + 4), 1)
        surface.blit(bg_surf, (bar_x - 2, bar_y - 2))

        # Fill
        ratio = max(0, min(1, fuel / 100.0))
        fill_h = int(bar_h * ratio)

        if ratio > 0.5:
            color = (80, 220, 120)
        elif ratio > 0.2:
            color = (220, 200, 60)
        else:
            color = (255, 70, 50)

        fill_rect = pygame.Rect(bar_x, bar_y + bar_h - fill_h, bar_w, fill_h)
        pygame.draw.rect(surface, color, fill_rect)

        # Label
        self._init_fonts()
        label = self._font_small.render("FUEL", True, (200, 210, 220))
        surface.blit(label, (bar_x - 2, bar_y + bar_h + 6))

    def _draw_status(self, surface, text, color):
        """Draw big status text in center."""
        self._init_fonts()
        text_surf = self._font_status.render(text, True, color)
        text_rect = text_surf.get_rect(center=(self.screen_w // 2,
                                                self.screen_h // 4))

        # Background panel
        pad = 16
        bg = pygame.Surface((text_rect.width + pad * 2,
                              text_rect.height + pad),
                             pygame.SRCALPHA)
        bg.fill((10, 10, 20, 180))
        surface.blit(bg, (text_rect.x - pad, text_rect.y - pad // 2))
        surface.blit(text_surf, text_rect)
