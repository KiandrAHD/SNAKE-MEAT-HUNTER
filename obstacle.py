"""
MODUL RINTANGAN & LEVEL
=================================
Menangani rintangan dinamis: Batu, Duri, dan Perangkap Pemburu.
Sistem level (Jungle, Desert, Hunter's Lair) sesuai skor.
"""

import random

import pygame

from config import (
    GRID_COLS, GRID_ROWS, HEADER_HEIGHT, CELL_SIZE,
    MODE_CLASSIC,
)


# -----------------------------------------------------------------------------
# RINTANGAN (DASAR)
# -----------------------------------------------------------------------------
class Obstacle:
    """Rintangan dasar dengan tipe spesifik."""

    TYPE_BATU = "batu"
    TYPE_DURI = "duri"
    TYPE_TRAP = "trap"

    LEVELS = {1: TYPE_BATU, 2: TYPE_DURI, 3: TYPE_TRAP}

    def __init__(self, grid_cell, level):
        self.col, self.row = grid_cell
        self.level = level
        self.kind = Obstacle.LEVELS.get(level, Obstacle.TYPE_BATU)
        self.active = True

    @property
    def grid_pos(self):
        return [self.col, self.row]

    def rect(self):
        return pygame.Rect(
            self.col * CELL_SIZE,
            HEADER_HEIGHT + self.row * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE,
        )

    def draw(self, surface):
        x = self.col * CELL_SIZE
        y = HEADER_HEIGHT + self.row * CELL_SIZE
        rect = self.rect()

        # --- Batu ---
        if self.kind == Obstacle.TYPE_BATU:
            pygame.draw.rect(surface, (90, 90, 100), rect, border_radius=4)
            pygame.draw.rect(surface, (45, 45, 55), rect, width=2, border_radius=4)
            # detail retak
            pygame.draw.line(surface, (70, 70, 80), (x + 4, y + 4),
                             (x + CELL_SIZE - 4, y + CELL_SIZE - 4), 2)
            pygame.draw.line(surface, (70, 70, 80), (x + CELL_SIZE - 4, y + 4),
                             (x + 4, y + CELL_SIZE - 4), 2)

        # --- Duri ---
        elif self.kind == Obstacle.TYPE_DURI:
            pygame.draw.polygon(surface, (160, 160, 70), [
                (x + 4, y + 2),
                (x + CELL_SIZE // 2, y + 4),
                (x + CELL_SIZE - 4, y + 2),
                (x + CELL_SIZE // 2, y + CELL_SIZE - 4),
            ])

        # --- Perangkap Pemburu (Hunter Trap) ---
        elif self.kind == Obstacle.TYPE_TRAP:
            points = [
                (x + CELL_SIZE // 2, y + 2),
                (x + 2, y + CELL_SIZE // 2),
                (x + CELL_SIZE - 2, y + CELL_SIZE // 2),
                (x + CELL_SIZE // 2, y + CELL_SIZE - 2),
            ]
            pygame.draw.polygon(surface, (220, 60, 60), points, width=2)
            pygame.draw.circle(surface, (255, 100, 100),
                               (x + CELL_SIZE // 2, y + CELL_SIZE // 2), 3)

    def update(self, playing, dt, current_score):
        """Untuk perangkap level 3 yang berpindah posisi."""
        if not playing:
            return
        if self.level >= 3:
            # Pindah posisi acak (di-clamp ke area dalam)
            self.col += random.choice([-1, 0, 1])
            self.row += random.choice([-1, 0, 1])
            self.col = max(1, min(GRID_COLS - 2, self.col))
            self.row = max(1, min(GRID_ROWS - 2, self.row))


# -----------------------------------------------------------------------------
# OBSTACLE MANAGER
# -----------------------------------------------------------------------------
class ObstacleManager:
    """Mengelola semua rintangan di board."""

    def __init__(self, snake, food_ref, mode):
        self.snake = snake
        self.food = food_ref
        self.mode = mode
        self.obstacles = []
        self.level = 1

    def reset(self):
        self.obstacles = []
        self.level = 1

    # ------------------------------------------------------------------
    def _get_occupied_cells(self):
        occupied = self.snake.get_all_positions()
        for f in self.food.meats:
            occupied.append(f.grid_pos)
        for o in self.obstacles:
            occupied.append([o.col, o.row])
        return occupied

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
    def get_level(self, current_score):
        """Level berdasarkan skor: 1 (Jungle), 2 (Desert), 3 (Hunter's Lair)."""
        if current_score >= 800:
            return 3
        if current_score >= 300:
            return 2
        return 1

    def _spawn_obstacles(self, current_score):
        """Spawn rintangan sesuai level aktif."""
        new_level = self.get_level(current_score)
        if new_level != self.level:
            self.level = new_level
            self.obstacles.clear()

        target_count = {1: 1, 2: 3, 3: 5}.get(self.level, 5)

        # Mode classic tidak pakai rintangan keras
        if self.mode == MODE_CLASSIC:
            self.obstacles.clear()
            return

        while len(self.obstacles) < target_count:
            cell = self._random_free(self._get_occupied_cells())
            if cell is None:
                break
            self.obstacles.append(Obstacle(cell, self.level))

    # ------------------------------------------------------------------
    def update(self, dt, current_score):
        """Update rintangan (spawn sesuai level + perangkap dinamis)."""
        self._spawn_obstacles(current_score)
        for o in self.obstacles:
            o.update(True, dt, current_score)

    def check_collision(self, head_pos):
        """Periksa kepala menabrak rintangan."""
        for o in self.obstacles:
            if o.grid_pos == head_pos:
                return True
        return False

    def draw(self, surface):
        for o in self.obstacles:
            o.draw(surface)