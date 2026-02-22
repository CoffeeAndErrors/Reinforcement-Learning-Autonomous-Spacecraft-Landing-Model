# ─────────────────────────────────────────────────────
# render/core/camera.py — World-to-screen coordinate conversion
# ─────────────────────────────────────────────────────


class Camera:
    """
    Converts world coordinates to screen pixels.
    Smooth vertical tracking via lerp, locked horizontally on pad.
    """

    def __init__(self, screen_w, screen_h, world_w=30.0, world_h=22.0):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.world_w = world_w
        self.world_h = world_h

        # Pixels per world unit
        self.scale_x = screen_w / world_w
        self.scale_y = screen_h / world_h

        # Camera offset (world coords) — centered on pad
        self.offset_x = world_w / 2.0
        self.offset_y = -3.0   # ground at ~85% screen height

        # Smooth tracking
        self._target_y = -3.0
        self._lerp_speed = 0.12     # faster tracking (was 0.08)

    def update(self, lander_y):
        """Smooth vertical tracking — keeps lander in upper-middle of screen."""
        # Target: keep lander at ~40% from top of screen
        desired_view_y = 0.40
        target = lander_y - self.world_h * desired_view_y

        # Clamp: never show below ground too much
        target = max(-3.0, target)

        self._target_y = target
        self.offset_y += (self._target_y - self.offset_y) * self._lerp_speed

    def world_to_screen(self, wx, wy):
        """Convert world (x, y) to screen (px, py). Y is flipped."""
        sx = (wx + self.offset_x) * self.scale_x
        sy = self.screen_h - (wy - self.offset_y) * self.scale_y
        return int(sx), int(sy)

    def world_to_screen_f(self, wx, wy):
        """Float precision version for sub-pixel drawing."""
        sx = (wx + self.offset_x) * self.scale_x
        sy = self.screen_h - (wy - self.offset_y) * self.scale_y
        return sx, sy

    def world_scale(self, world_size):
        """Convert a world-space size to pixel size."""
        return int(world_size * self.scale_x)

    def world_scale_f(self, world_size):
        """Float precision scale."""
        return world_size * self.scale_x

    def reset(self):
        """Reset camera to default."""
        self.offset_y = -3.0
        self._target_y = -3.0
