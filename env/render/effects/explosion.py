# ─────────────────────────────────────────────────────
# render/effects/explosion.py — Expanding ring explosion animation
# ─────────────────────────────────────────────────────

import pygame
import math
import random


class ExplosionParticle:
    __slots__ = ['x', 'y', 'vx', 'vy', 'life', 'max_life', 'size', 'color']

    def __init__(self, x, y, vx, vy, life, size, color):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.size = size
        self.color = color


class Explosion:
    """Expanding ring explosion with debris particles."""

    def __init__(self, camera):
        self.camera = camera
        self.active = False
        self.particles = []
        self._ring_radius = 0.0
        self._ring_alpha = 255
        self._ring_pos = (0, 0)
        self._timer = 0.0
        self._duration = 1.5
        self._rng = random.Random()

    def trigger(self, x, y):
        """Start explosion at world position."""
        self.active = True
        self._timer = 0.0
        self._ring_radius = 0.1
        self._ring_alpha = 255
        self._ring_pos = (x, y)
        self.particles.clear()

        # Generate debris particles
        for _ in range(45):
            angle = self._rng.uniform(0, math.pi * 2)
            speed = self._rng.uniform(1.0, 5.0)
            vx = speed * math.cos(angle)
            vy = speed * math.sin(angle)
            life = self._rng.uniform(0.4, 1.2)
            size = self._rng.uniform(0.04, 0.15)

            r = self._rng.random()
            if r < 0.3:
                color = (255, 255, 200)  # core
            elif r < 0.6:
                color = (255, 160, 40)   # fire
            elif r < 0.85:
                color = (255, 100, 20)   # ember
            else:
                color = (100, 90, 80)    # smoke

            self.particles.append(
                ExplosionParticle(x, y, vx, vy, life, size, color)
            )

    def update(self, dt=0.05):
        """Update explosion state."""
        if not self.active:
            return

        self._timer += dt
        if self._timer >= self._duration:
            self.active = False
            self.particles.clear()
            return

        # Expand ring
        self._ring_radius += 4.0 * dt
        self._ring_alpha = int(255 * (1.0 - self._timer / self._duration))

        # Update particles
        alive = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0:
                continue
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vy -= 1.0 * dt  # gravity
            p.vx *= 0.98
            p.size *= 0.98
            alive.append(p)
        self.particles = alive

    def draw(self, surface):
        """Draw explosion effect."""
        if not self.active:
            return

        cam = self.camera

        # Expanding ring
        rx, ry = cam.world_to_screen(*self._ring_pos)
        ring_r = max(3, cam.world_scale(self._ring_radius))
        alpha = max(0, min(255, self._ring_alpha))

        if alpha > 10:
            ring_surf = pygame.Surface((ring_r * 2 + 4, ring_r * 2 + 4),
                                        pygame.SRCALPHA)
            pygame.draw.circle(ring_surf, (255, 160, 40, alpha // 2),
                               (ring_r + 2, ring_r + 2), ring_r)
            pygame.draw.circle(ring_surf, (255, 255, 200, alpha),
                               (ring_r + 2, ring_r + 2), ring_r, 2)
            surface.blit(ring_surf, (rx - ring_r - 2, ry - ring_r - 2))

        # Particles
        for p in self.particles:
            sx, sy = cam.world_to_screen(p.x, p.y)
            r = max(1, cam.world_scale(p.size))
            alpha_ratio = p.life / p.max_life
            a = int(220 * alpha_ratio)
            if r <= 2:
                blended = tuple(int(c * alpha_ratio) for c in p.color)
                pygame.draw.circle(surface, blended, (sx, sy), r)
            else:
                ps = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.circle(ps, (*p.color, a), (r, r), r)
                surface.blit(ps, (sx - r, sy - r))

    def reset(self):
        """Reset explosion state."""
        self.active = False
        self.particles.clear()
