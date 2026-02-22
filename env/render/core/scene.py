# ─────────────────────────────────────────────────────
# render/core/scene.py — Scene compositor
# ─────────────────────────────────────────────────────

from ..background.starfield import Starfield
from ..background.parallax_layer import ParallaxLayer
from ..terrain.moon_surface import MoonSurface
from ..terrain.craters import Craters
from ..terrain.landing_pad import LandingPad
from ..lander.lander_body import LanderBody
from ..lander.lander_legs import LanderLegs
from ..lander.engine_flame import EngineFlame
from ..lander.exhaust_particles import ExhaustParticles
from ..lander.shadow import Shadow
from ..effects.explosion import Explosion
from ..effects.landing_glow import LandingGlow
from ..effects.screen_shake import ScreenShake
from ..ui.hud import HUD
from ..ui.telemetry_panel import TelemetryPanel
from .camera import Camera


class Scene:
    """
    Composes all visual layers in correct draw order.
    Does NOT own the pygame display — that belongs to Renderer.
    """

    def __init__(self, screen_w, screen_h):
        self.screen_w = screen_w
        self.screen_h = screen_h

        # Camera
        self.camera = Camera(screen_w, screen_h)

        # Background (drawn first)
        self.starfield = Starfield(screen_w, screen_h)
        self.parallax = ParallaxLayer(screen_w, screen_h,
                                       parallax_factor=0.12,
                                       base_y_ratio=0.82,
                                       amplitude=25,
                                       color=(25, 23, 32))

        # Terrain
        self.moon_surface = MoonSurface(screen_w, screen_h, self.camera)
        self.craters = Craters(screen_w, screen_h, self.camera)
        self.landing_pad = LandingPad(self.camera)

        # Lander components
        self.lander_body = LanderBody(self.camera)
        self.lander_legs = LanderLegs(self.camera)
        self.engine_flame = EngineFlame(self.camera)
        self.exhaust_particles = ExhaustParticles(self.camera)
        self.shadow = Shadow(self.camera)

        # Effects
        self.explosion = Explosion(self.camera)
        self.landing_glow = LandingGlow(self.camera)
        self.screen_shake = ScreenShake()

        # UI
        self.hud = HUD(screen_w, screen_h)
        self.telemetry = TelemetryPanel(screen_w, screen_h)

        # State
        self._last_action = 0
        self._status_triggered = False

    def update(self, state, action=0, status=None, dt=0.05):
        """Update all animated components."""
        x, y, vx, vy, angle, ang_vel, fuel = state
        self._last_action = action

        # Camera tracking
        self.camera.update(y)

        # Particles
        thrust_active = (action == 1 and fuel > 0)
        self.exhaust_particles.emit(x, y, angle, thrust_active)
        self.exhaust_particles.update(dt)

        # Effects
        self.explosion.update(dt)
        self.landing_glow.update(dt)
        self.screen_shake.update(dt)

        # Trigger effects on status change
        if status and not self._status_triggered:
            self._status_triggered = True
            if status == "Crashed":
                self.explosion.trigger(x, y)
                self.screen_shake.trigger(intensity=10.0, duration=0.5)
            elif status == "Landed":
                self.landing_glow.trigger(x, y)

    def draw(self, surface, state, status=None):
        """Draw all layers in correct order."""
        x, y, vx, vy, angle, ang_vel, fuel = state

        action = self._last_action
        thrust_active = (action == 1 and fuel > 0)

        # ── Layer 1: Background ──
        self.starfield.draw(surface)
        self.parallax.draw(surface, self.camera.offset_y)

        # ── Layer 2: Terrain ──
        self.moon_surface.draw(surface)
        self.craters.draw(surface)
        self.landing_pad.draw(surface)

        # ── Layer 3: Shadow (before lander) ──
        if status != "Crashed":
            self.shadow.draw(surface, x, y)

        # ── Layer 4: Lander ──
        if status != "Crashed" or not self.explosion.active:
            # Exhaust particles (behind lander)
            self.exhaust_particles.draw(surface)
            # Engine flame
            self.engine_flame.draw(surface, x, y, angle, thrust_active)
            # Legs
            self.lander_legs.draw(surface, x, y, angle)
            # Body
            self.lander_body.draw(surface, x, y, angle)

        # ── Layer 5: Effects ──
        self.explosion.draw(surface)
        self.landing_glow.draw(surface)

        # ── Layer 6: UI ──
        self.hud.draw(surface, state, status)
        self.telemetry.draw(surface, state)

    def reset(self):
        """Reset all animated state for new episode."""
        self.camera.reset()
        self.exhaust_particles.clear()
        self.explosion.reset()
        self.landing_glow.reset()
        self.screen_shake.reset()
        self._last_action = 0
        self._status_triggered = False
