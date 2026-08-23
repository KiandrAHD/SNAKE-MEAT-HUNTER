"""
MODUL MAKANAN & POWER-UP
=================================
Menangani variasi daging (biasa, emas, beracun) dan
item power-up (Speed Booster, Shield/Invincibility, Meat Magnet).
"""

import random

import pygame

from config import (
    GRID_ROWS, GRID_COLS,
    HEADER_HEIGHT, CELL_SIZE,
    POIN_DAGING_DASAR, POIN_SUPERFOOD, SUPERFOOD_LIFETIME,
    WARNA_DAGING, WARNA_DAGING_SHADOW, WARNA_DAGING_HL,
    WARNA_DAGING_SUPER, WARNA_DAGING_GLOW,
)


# -----------------------------------------------------------------------------
# DAGING BIASA (RAW MEAT)
# -----------------------------------------------------------------------------
class RawMeat:
    """Daging biasa (merah). +100 poin & +1 segmen."""

    def __init__(self, col, row):
        self.col = col
        self.row = row
        self.points = POIN_DAGING_DASAR

    @property
    def grid_pos(self):
        return [self.col, self.row]

    def draw(self, surface):
        x = self.col * CELL_SIZE + CELL_SIZE // 2
        y = HEADER_HEIGHT + self.row * CELL_SIZE + CELL_SIZE // 2

        # Bayangan
        shadow = pygame.Rect(self.col * CELL_SIZE + 2,
                             HEADER_HEIGHT + self.row * CELL_SIZE + 2,
                             CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.ellipse(surface, WARNA_DAGING_SHADOW, shadow)

        # Bola daging
        radius = CELL_SIZE // 2 - 3
        pygame.draw.circle(surface, WARNA_DAGING, (x, y), radius)

        # Highlight
        hl = pygame.Rect(x - radius // 2, y - radius // 2,
                         radius, radius // 2)
        pygame.draw.ellipse(surface, WARNA_DAGING_HL, hl)


# -----------------------------------------------------------------------------
# DAGING EMAS (GOLDEN MEAT)
# -----------------------------------------------------------------------------
class GoldenMeat(RawMeat):
    """Daging emas. +300 poin, muncul 8 detik (lifetime), berkedip saat hampir habis."""

    def __init__(self, col, row, lifetime=SUPERFOOD_LIFETIME):
        super().__init__(col, row)
        self.points = POIN_SUPERFOOD
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.is_golden = True

    def update(self, dt):
        self.lifetime -= dt

    def is_expired(self):
        return self.lifetime <= 0.0

    def _is_blinking(self):
        return self.lifetime < self.max_lifetime * 0.3

    def draw(self, surface):
        x = self.col * CELL_SIZE + CELL_SIZE // 2
        y = HEADER_HEIGHT + self.row * CELL_SIZE + CELL_SIZE // 2

        if self._is_blinking() and int(self.lifetime * 8) % 2 == 0:
            return  # mode blink: hilang sementara

        # Efek glow
        glow_radius = CELL_SIZE // 2 + 5
        glow = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*WARNA_DAGING_GLOW, 90),
                           (glow_radius, glow_radius), glow_radius)
        surface.blit(glow, (x - glow_radius, y - glow_radius))

        # Bayangan
        shadow = pygame.Rect(self.col * CELL_SIZE + 2,
                             HEADER_HEIGHT + self.row * CELL_SIZE + 2,
                             CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.ellipse(surface, (180, 130, 0), shadow)

        # Bola emas
        radius = CELL_SIZE // 2 - 3
        pygame.draw.circle(surface, WARNA_DAGING_SUPER, (x, y), radius)

        # Highlight
        hl = pygame.Rect(x - radius // 2, y - radius // 2 + 1,
                         radius, radius // 2)
        pygame.draw.ellipse(surface, WARNA_DAGING_GLOW, hl)

        # Timer bar
        if self.lifetime > 0:
            bar_w = CELL_SIZE - 6
            bar_x = self.col * CELL_SIZE + 3
            bar_y = HEADER_HEIGHT + self.row * CELL_SIZE + CELL_SIZE - 5
            remain = max(0.0, self.lifetime / self.max_lifetime)
            fill = int(bar_w * remain)
            pygame.draw.rect(surface, (60, 60, 60), (bar_x, bar_y, bar_w, 3))
            if fill > 0:
                pygame.draw.rect(surface, (255, 255, 255), (bar_x, bar_y, fill, 3))


# -----------------------------------------------------------------------------
# DAGING BERACUN (POISONED MEAT)
# -----------------------------------------------------------------------------
class PoisonedMeat(RawMeat):
    """Daging beracun. Memotong panjang ular & memberi disorientasi/kecepatan sementara."""

    def __init__(self, col, row):
        super().__init__(col, row)
        self.points = 0
        self.is_poison = True

    def draw(self, surface):
        x = self.col * CELL_SIZE + CELL_SIZE // 2
        y = HEADER_HEIGHT + self.row * CELL_SIZE + CELL_SIZE // 2

        radius = CELL_SIZE // 2 - 3
        # Bola ungu kehijauan beracun
        pygame.draw.circle(surface, (150, 60, 190), (x, y), radius)

        # Bintik racun
        for dx, dy in [(-3, -3), (3, -2), (-2, 3), (3, 3)]:
            pygame.draw.circle(surface, (90, 220, 90),
                               (x + dx, y + dy), 2)

        # Highlight
        hl = pygame.Rect(x - radius // 2, y - radius // 2,
                         radius, radius // 2)
        pygame.draw.ellipse(surface, (220, 160, 240), hl)


# -----------------------------------------------------------------------------
# POWER-UP (ITEM EFEK SPESIAL)
# -----------------------------------------------------------------------------
class PowerUp:
    """Power-up dasar dengan tipe tertentu."""

    TYPE_SPEED = "speed"
    TYPE_SHIELD = "shield"
    TYPE_MAGNET = "magnet"

    DURATIONS = {
        TYPE_SPEED: 5.0,
        TYPE_SHIELD: 6.0,
        TYPE_MAGNET: 7.0,
    }

    COLORS = {
        TYPE_SPEED: (255, 220, 60),     # Kuning ⚡
        TYPE_SHIELD: (90, 180, 255),    # Biru 🛡️
        TYPE_MAGNET: (255, 120, 200),   # Pink 🧲
    }

    def __init__(self, col, row, kind):
        self.col = col
        self.row = row
        self.kind = kind
        self.duration = PowerUp.DURATIONS[kind]

    @property
    def grid_pos(self):
        return [self.col, self.row]

    def draw(self, surface):
        x = self.col * CELL_SIZE + CELL_SIZE // 2
        y = HEADER_HEIGHT + self.row * CELL_SIZE + CELL_SIZE // 2
        color = PowerUp.COLORS[self.kind]

        # Glow
        glow_radius = CELL_SIZE // 2 + 4
        glow = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        glow.fill((0, 0, 0, 0))
        pygame.draw.circle(glow, (*color, 100), (glow_radius, glow_radius), glow_radius)
        surface.blit(glow, (x - glow_radius, y - glow_radius))

        # Lingkaran inti
        radius = CELL_SIZE // 2 - 3
        pygame.draw.circle(surface, color, (x, y), radius, 2)

        # Emblem kecil di tengah
        pygame.draw.circle(surface, color, (x, y), radius // 2)


# -----------------------------------------------------------------------------
# FOOD MANAGER — Mengatur semua daging & power-up di board
# -----------------------------------------------------------------------------
class FoodManager:
    """Mengelola spawning, lifetime, dan deteksi makan daging/power-up."""

    def __init__(self, snake_ref):
        self.snake = snake_ref
        self.meats = []          # list RawMeat/GoldenMeat/PoisonedMeat
        self.powerups = []       # list PowerUp
        self.spawned_super_set = set()
        self._reset()

    def _reset(self):
        self.meats = []
        self.powerups = []
        self.spawned_super_set = set()

    # ------------------------------------------------------------------
    def _occupied_cells(self, exclude=None):
        occ = self.snake.get_all_positions()
        for m in self.meats:
            if m is not exclude:
                occ.append(m.grid_pos)
        for p in self.powerups:
            occ.append(p.grid_pos)
        return occ

    def _random_free(self, occupied):
        free = []
        for row in range(1, GRID_ROWS - 1):
            for col in range(1, GRID_COLS - 1):
                if [col, row] not in occupied:
                    free.append([col, row])
        if not free:
            return None
        return random.choice(free)

    # ------------------------------------------------------------------
    def spawn_meat(self, count=1, poison_chance=0.0, golden=False):
        """Spawn daging (biasa / emas / beracun) di posisi valid."""
        for _ in range(count):
            cell = self._random_free(self._occupied_cells())
            if cell is None:
                break
            if golden:
                self.meats.append(GoldenMeat(cell[0], cell[1]))
            elif random.random() < poison_chance:
                self.meats.append(PoisonedMeat(cell[0], cell[1]))
            else:
                self.meats.append(RawMeat(cell[0], cell[1]))

    # ------------------------------------------------------------------
    def spawn_powerup(self):
        """Spawn power-up acak di posisi valid."""
        cell = self._random_free(self._occupied_cells())
        if cell is None:
            return
        kind = random.choice([PowerUp.TYPE_SPEED, PowerUp.TYPE_SHIELD, PowerUp.TYPE_MAGNET])
        self.powerups.append(PowerUp(cell[0], cell[1], kind))

    # ------------------------------------------------------------------
    def ensure_meat_available(self, target_count=2):
        while len([m for m in self.meats if not getattr(m, 'is_golden', False)]) < target_count:
            self.spawn_meat(1)

    # ------------------------------------------------------------------
    def maybe_spawn_golden(self, current_score):
        trigger = current_score // 100
        if (trigger > 0 and trigger not in self.spawned_super_set
                and not any(getattr(m, 'is_golden', False) for m in self.meats)):
            self.spawn_meat(1, golden=True)
            self.spawned_super_set.add(trigger)

    # ------------------------------------------------------------------
    def update(self, dt, current_score, elapsed):
        """Update lifetime golden meat, spawn golden & powerups berkala."""
        # Golden meat lifetime
        for m in self.meats[:]:
            if isinstance(m, GoldenMeat):
                m.update(dt)
                if m.is_expired():
                    self.meats.remove(m)

        self.maybe_spawn_golden(current_score)

        # Spawn power-up berkala (makin sering di level tinggi)
        spawn_interval = max(6.0, 12.0 - elapsed * 0.01)
        if random.random() < dt / spawn_interval and len(self.powerups) < 2:
            self.spawn_powerup()

    # ------------------------------------------------------------------
    def check_eat_meat(self, head):
        """Cek kepala menabrak daging. Return (points, kind, grid_pos)."""
        for m in self.meats[:]:
            if m.grid_pos == head:
                self.meats.remove(m)
                kind = 'golden' if isinstance(m, GoldenMeat) else (
                    'poison' if isinstance(m, PoisonedMeat) else 'raw')
                return m.points, kind, m.grid_pos
        return 0, None, None

    def check_eat_powerup(self, head):
        """Cek kepala menabrak power-up. Return kind atau None."""
        for p in self.powerups[:]:
            if p.grid_pos == head:
                self.powerups.remove(p)
                return p.kind
        return None

    # ------------------------------------------------------------------
    def apply_magnet(self, head_pos):
        """Tarik daging terdekat (radius magnet) satu sel menuju kepala."""
        for m in self.meats:
            dist = abs(m.col - head_pos[0]) + abs(m.row - head_pos[1])
            if dist <= 6:
                dc = 0 if m.col == head_pos[0] else (1 if head_pos[0] > m.col else -1)
                dr = 0 if m.row == head_pos[1] else (1 if head_pos[1] > m.row else -1)
                m.col += dc
                m.row += dr

    # ------------------------------------------------------------------
    def draw(self, surface):
        for m in self.meats:
            m.draw(surface)
        for p in self.powerups:
            p.draw(surface)