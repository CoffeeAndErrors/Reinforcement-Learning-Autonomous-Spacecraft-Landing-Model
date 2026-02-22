# ─────────────────────────────────────────────────────
# render/core/renderer.py — Main renderer entry point
# ─────────────────────────────────────────────────────

import pygame
from .scene import Scene


class Renderer:
    """
    Main rendering engine. Manages pygame display and scene composition.

    Usage:
        renderer = Renderer()       # creates the window
        renderer.render(state)      # draws one frame
        renderer.render(state, status="Landed")
        renderer.close()            # cleanup

    The renderer is fully optional — only instantiate when render_mode="human".
    """

    SCREEN_W = 900
    SCREEN_H = 600
    FPS = 60
    WINDOW_TITLE = "Lunar Lander — RL Simulation"

    def __init__(self, width=None, height=None):
        self._width = width or self.SCREEN_W
        self._height = height or self.SCREEN_H

        # Initialize pygame
        pygame.init()
        pygame.display.set_caption(self.WINDOW_TITLE)

        self._screen = pygame.display.set_mode((self._width, self._height))
        self._clock = pygame.time.Clock()

        # Offscreen buffer for screen shake
        self._buffer = pygame.Surface((self._width, self._height)).convert()

        # Scene graph
        self._scene = Scene(self._width, self._height)

        self._running = True
        self._reset_requested = False

        # ── Reset button geometry (top-right corner) ──
        btn_w, btn_h = 100, 32
        margin = 12
        self._btn_rect = pygame.Rect(
            self._width - btn_w - margin, margin, btn_w, btn_h
        )
        self._btn_font  = pygame.font.SysFont("segoeui", 14, bold=True)
        self._btn_hover = False

    # ─────────────────────────────────────────────────────
    def render(self, state, action=0, status=None, dt=0.05):
        """
        Render a single frame.

        Args:
            state: [x, y, vx, vy, angle, ang_vel, fuel]
            action: current action (0=noop, 1=thrust, 2=left, 3=right)
            status: None | "Landed" | "Crashed"
            dt: physics timestep (for animation speed)

        Returns:
            True if window is still open, False if user closed it.
        """
        if not self._running:
            return False

        # ── Mouse position for hover detection ──
        mouse_pos = pygame.mouse.get_pos()
        self._btn_hover = self._btn_rect.collidepoint(mouse_pos)

        # ── Handle window events (non-blocking) ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._running = False
                    return False
                if event.key == pygame.K_r:
                    self._reset_requested = True
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self._btn_rect.collidepoint(event.pos):
                    self._reset_requested = True

        # Update scene
        self._scene.update(state, action, status, dt)

        # Draw to buffer
        self._buffer.fill((5, 5, 15))
        self._scene.draw(self._buffer, state, status)

        # Draw Reset button onto buffer
        self._draw_reset_button(self._buffer)

        # Apply screen shake
        shake = self._scene.screen_shake.offset
        self._screen.fill((0, 0, 0))
        self._screen.blit(self._buffer, shake)

        # Flip
        pygame.display.flip()
        self._clock.tick(self.FPS)

        return True

    # ─────────────────────────────────────────────────────
    def _draw_reset_button(self, surface):
        """Draw a rounded Reset button with hover highlight."""
        r = self._btn_rect

        # Background
        bg_color  = (55, 75, 110) if self._btn_hover else (30, 42, 65)
        brd_color = (90, 140, 210) if self._btn_hover else (55, 80, 130)

        pygame.draw.rect(surface, bg_color,  r, border_radius=8)
        pygame.draw.rect(surface, brd_color, r, width=1, border_radius=8)

        # ↺ icon + label
        icon  = self._btn_font.render("↺", True, (180, 210, 255))
        label = self._btn_font.render("RESET", True, (180, 210, 255))

        icon_x  = r.x + 10
        label_x = icon_x + icon.get_width() + 6
        text_y  = r.centery - label.get_height() // 2

        surface.blit(icon,  (icon_x,  text_y))
        surface.blit(label, (label_x, text_y))

        # Tooltip hint when not hovering
        if not self._btn_hover:
            if not hasattr(self, '_hint_font'):
                self._hint_font = pygame.font.SysFont("monospace", 11)
            tip = self._hint_font.render("[R]", True, (70, 85, 115))
            surface.blit(tip, (r.right - tip.get_width() - 5,
                               r.bottom + 3))

    # ─────────────────────────────────────────────────────
    def pop_reset_request(self):
        """Returns True once if reset was requested (click or R key)."""
        if self._reset_requested:
            self._reset_requested = False
            return True
        return False

    def reset(self):
        """Reset scene for new episode."""
        self._scene.reset()

    def close(self):
        """Cleanup pygame resources."""
        if self._running:
            self._running = False
            pygame.quit()

    @property
    def is_open(self):
        return self._running
