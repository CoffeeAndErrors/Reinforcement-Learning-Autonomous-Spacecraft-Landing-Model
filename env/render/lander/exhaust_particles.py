# ─────────────────────────────────────────────────────
# render/lander/exhaust_particles.py — Particle system for exhaust
# ─────────────────────────────────────────────────────

import pygame
import random
import math


class Particle:
    __slots__ = ['x', 'y', 'vx', 'vy', 'life', 'max_life', 'size', 'color_idx']

    def __init__(self, x, y, vx, vy, life, size, color_idx):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.size = size
        self.color_idx = color_idx


class ExhaustParticles:
    """Particle system for engine exhaust with fading."""

    COLORS = [
        (255, 180, 80),    # hot
        (200, 140, 60),    # warm
        (120, 100, 80),    # cool
        (80, 70, 60),      # faint
    ]

    def __init__(self, camera, max_particles=80):
        self.camera = camera
        self.particles = []
        self.max_particles = max_particles
        self._rng = random.Random()

    def emit(self, x, y, angle, thrust_active):
        """Emit particles from engine nozzle."""
        if not thrust_active:
            return

        # Emit 2-4 particles per frame when thrusting
        for _ in range(self._rng.randint(2, 4)):
            if len(self.particles) >= self.max_particles:
                break

            # Nozzle position (below lander)
            noz_offset = 0.75
            px = x + noz_offset * math.sin(angle) + self._rng.uniform(-0.1, 0.1)
            py = y - noz_offset * math.cos(angle)

            # Velocity: downward relative to lander + spread
            spread = self._rng.uniform(-0.4, 0.4)
            speed = self._rng.uniform(1.5, 3.5)
            pvx = speed * math.sin(angle + spread)
            pvy = -speed * math.cos(angle + spread)

            life = self._rng.uniform(0.3, 0.8)
            size = self._rng.uniform(0.05, 0.12)
            color_idx = self._rng.randint(0, len(self.COLORS) - 1)

            self.particles.append(Particle(px, py, pvx, pvy,
                                           life, size, color_idx))

    def update(self, dt=0.05):
        """Update particle positions and lifetimes."""
        alive = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0:
                continue
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vy -= 0.5 * dt  # slight upward drift
            p.size *= 0.97    # shrink
            alive.append(p)
        self.particles = alive

    def draw(self, surface):
        """Draw all particles with alpha fading."""
        cam = self.camera
        for p in self.particles:
            sx, sy = cam.world_to_screen(p.x, p.y)
            r = max(1, cam.world_scale(p.size))
            alpha_ratio = p.life / p.max_life
            alpha = int(200 * alpha_ratio)
            color = self.COLORS[p.color_idx]

            if r <= 2:
                blended = tuple(int(c * alpha_ratio) for c in color)
                pygame.draw.circle(surface, blended, (sx, sy), r)
            else:
                ps = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.circle(ps, (*color, alpha), (r, r), r)
                surface.blit(ps, (sx - r, sy - r))

    def clear(self):
        """Remove all particles."""
        self.particles.clear()
