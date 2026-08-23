"""
MODUL EFEK (PARTICLE, TEKS MELAYANG, GEMPA LAYAR)
=================================================
Menangani efek partikel (saat ular makan daging),
teks melayang (+100, +300, POWER UP!), dan efek *Screen Shake* saat
tabrakan/tumbang atau Game Over.
"""

import math
import random

import pygame


# -----------------------------------------------------------------------------
# TEKS MELAYANG (FLOATING TEXT)
# -----------------------------------------------------------------------------
class FloatingText:
    """Teks kecil yang melayang naik lalu pudar."""

    def __init__(self, x, y, text, color=(255, 255, 255), lifetime=1.2, velocity=40.0):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.vy = velocity
        self.alive = True

    def update(self, dt):
        self.lifetime -= dt
        self.y -= self.vy * dt
        if self.lifetime <= 0:
            self.alive = False

    def draw(self, surface, font):
        if not self.alive:
            return
        alpha = int(max(0.0, min(1.0, self.lifetime / self.max_lifetime)) * 255)
        # Render ke surface transparan agar alpha bekerja
        render_surf = pygame.Surface((120, 30), pygame.SRCALPHA)
        txt_surf = font.render(self.text, True, self.color)
        render_surf.set_alpha(alpha)
        render_surf.blit(txt_surf, (0, 0))
        surface.blit(render_surf, (int(self.x), int(self.y)))


# -----------------------------------------------------------------------------
# PARTIKEL BURST (SAAT MAKAN DAGING)
# -----------------------------------------------------------------------------
class ParticleBurst:
    """Efek partikel kecil saat ular makan daging (+) & power-up."""

    def __init__(self, x, y, color=(255, 220, 120), count=12, speed=120.0):
        self.alive = True
        self.particles = []
        self.lifetime = 0.5

        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            vel = random.uniform(speed * 0.3, speed)
            p = {
                "x": x,
                "y": y,
                "vx": math.cos(angle) * vel,
                "vy": math.sin(angle) * vel,
                "lifetime": random.uniform(0.3, 0.6),
                "size": random.uniform(2, 4),
                "color": color,
            }
            self.particles.append(p)

    def update(self, dt):
        for p in self.particles[:]:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] += 600 * dt        # gravitasi ringan
            p["lifetime"] -= dt
            if p["lifetime"] <= 0:
                self.particles.remove(p)
        if not self.particles or self.lifetime <= 0:
            self.alive = False

    def draw(self, surface):
        if not self.alive:
            return
        for p in self.particles:
            pygame.draw.circle(surface, p["color"],
                               (int(p["x"]), int(p["y"])), int(p["size"]))


# -----------------------------------------------------------------------------
# MANAJER EFEK
# -----------------------------------------------------------------------------
class EffectManager:
    """Mengelola floating text, partikel burst, dan screen shake."""

    def __init__(self, hs_ref):
        self.highscore = hs_ref
        self.float_texts = []
        self.bursts = []
        self.shake_duration = 0.0
        self.shake_intensity = 0.0
        self.max_shake_duration = 0.4
        self.max_shake_intensity = 12.0

    def reset(self):
        self.float_texts = []
        self.bursts = []
        self.shake_duration = 0.0
        self.shake_intensity = 0.0

    # ------------------------------------------------------------------
    def add_floating_text(self, x, y, txt, color=(255, 255, 255)):
        self.float_texts.append(FloatingText(x, y, txt, color))

    def spawn_burst(self, x, y, color=(255, 220, 120), count=12):
        self.bursts.append(ParticleBurst(x, y, color, count=count))

    def trigger_shake(self, duration=0.3, intensity=6.0):
        self.shake_duration = duration
        self.shake_intensity = intensity
        self.max_shake_duration = max(0.01, duration)
        self.max_shake_intensity = intensity

    def update(self, dt):
        for ft in self.float_texts[:]:
            ft.update(dt)
            if not ft.alive:
                self.float_texts.remove(ft)

        for b in self.bursts[:]:
            b.update(dt)
            if not b.alive:
                self.bursts.remove(b)

        if self.shake_duration > 0:
            self.shake_duration -= dt
            if self.shake_duration <= 0:
                self.shake_duration = 0.0
                self.shake_intensity = 0.0

    # ------------------------------------------------------------------
    def get_shake_offset(self):
        """Return offset (x, y) untuk efek gempa layar."""
        if self.shake_duration <= 0:
            return (0.0, 0.0)
        t = 1.0 - (self.shake_duration / self.max_shake_duration)
        intensity = self.shake_intensity * t
        return (random.uniform(-intensity, intensity),
                random.uniform(-intensity, intensity))

    def draw(self, surface, game_font):
        for ft in self.float_texts:
            ft.draw(surface, game_font)
        for b in self.bursts:
            b.draw(surface)