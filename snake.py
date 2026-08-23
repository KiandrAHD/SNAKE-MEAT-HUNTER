"""
MODUL ULAR (SNAKE)
=================================
Menangani kelas Snake: posisi, gerakan, input buffer anti-bug,
pertumbuhan/pemotongan, state power-up (shield, speed), dan rendering.
"""

from config import (
    GRID_COLS, GRID_ROWS, HEADER_HEIGHT, CELL_SIZE,
    DIR_ATAS, DIR_BAWAH, DIR_KIRI, DIR_KANAN,
    WARNA_ULAR_KEPALA, WARNA_ULAR_BADAN,
    WARNA_MATA, WARNA_PUPIL, WARNA_LIDAH,
)


class Direction:
    """Helper untuk validasi arah & mencegah pembalikan 180 derajat."""

    @staticmethod
    def is_opposite(a, b):
        return (a[0] == -b[0] and a[1] == -b[1])

    @staticmethod
    def from_key(key, pygame_k=None):
        """Konversi tombol pygame menjadi vektor arah."""
        import pygame
        if key in (pygame.K_UP, pygame.K_w):
            return DIR_ATAS
        if key in (pygame.K_DOWN, pygame.K_s):
            return DIR_BAWAH
        if key in (pygame.K_LEFT, pygame.K_a):
            return DIR_KIRI
        if key in (pygame.K_RIGHT, pygame.K_d):
            return DIR_KANAN
        return None


class Snake:
    """Ular utama dengan state power-up."""

    def __init__(self, start_col, start_row, start_dir=DIR_KANAN):
        self.head = [start_col, start_row]
        self.body = [
            [start_col - 1, start_row],
            [start_col - 2, start_row],
            [start_col - 3, start_row],
        ]
        self.direction = start_dir
        self.input_buffer = []
        self.grow_pending = 0
        self.alive = True

        # State power-up
        self.shield_active = False
        self.shield_timer = 0.0
        self.speed_boost_active = False
        self.speed_boost_timer = 0.0
        self.magnet_active = False
        self.magnet_timer = 0.0

    def reset(self, start_col, start_row, start_dir=DIR_KANAN):
        self.head = [start_col, start_row]
        self.body = [
            [start_col - 1, start_row],
            [start_col - 2, start_row],
            [start_col - 3, start_row],
        ]
        self.direction = start_dir
        self.input_buffer = []
        self.grow_pending = 0
        self.alive = True

        self.shield_active = False
        self.shield_timer = 0.0
        self.speed_boost_active = False
        self.speed_boost_timer = 0.0
        self.magnet_active = False
        self.magnet_timer = 0.0

    # ------------------------------------------------------------------
    def change_direction(self, new_dir):
        """Masukkan arah ke buffer dengan validasi anti-180 derajat."""
        if len(self.input_buffer) >= 4:
            return
        last_valid = self.input_buffer[-1] if self.input_buffer else self.direction
        if Direction.is_opposite(new_dir, last_valid):
            return
        if new_dir == last_valid:
            return
        self.input_buffer.append(new_dir)

    def queue_growth(self, amount=1):
        self.grow_pending += amount

    # ------------------------------------------------------------------
    def update(self):
        """Proses satu langkah gerakan ular."""
        if not self.alive:
            return
        if self.input_buffer:
            self.direction = self.input_buffer.pop(0)

        new_head = [self.head[0] + self.direction[0],
                    self.head[1] + self.direction[1]]
        self.body.insert(0, list(self.head))
        self.head = new_head

        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()

    # ------------------------------------------------------------------
    def cut_tail(self, segments=1):
        """Potong ekor sebanyak N segmen (untuk daging beracun)."""
        removed = 0
        while self.body and removed < segments:
            self.body.pop()
            removed += 1

    # ------------------------------------------------------------------
    # POWER-UP MANAGER
    # ------------------------------------------------------------------
    def activate_shield(self, duration):
        self.shield_active = True
        self.shield_timer = duration

    def activate_speed(self, duration):
        self.speed_boost_active = True
        self.speed_boost_timer = duration

    def activate_magnet(self, duration):
        self.magnet_active = True
        self.magnet_timer = duration

    def update_powerups(self, dt):
        if self.shield_active:
            self.shield_timer -= dt
            if self.shield_timer <= 0:
                self.shield_active = False
        if self.speed_boost_active:
            self.speed_boost_timer -= dt
            if self.speed_boost_timer <= 0:
                self.speed_boost_active = False
        if self.magnet_active:
            self.magnet_timer -= dt
            if self.magnet_timer <= 0:
                self.magnet_active = False

    def get_current_speed_multiplier(self):
        """Return multiplier kecepatan (1.0 normal, 1.5 saat speed boost)."""
        return 1.5 if self.speed_boost_active else 1.0

    def get_active_powerups(self):
        """Return dict power-up yang sedang aktif (untuk HUD)."""
        data = {}
        if self.shield_active:
            data['shield'] = max(0.0, self.shield_timer)
        if self.speed_boost_active:
            data['speed'] = max(0.0, self.speed_boost_timer)
        if self.magnet_active:
            data['magnet'] = max(0.0, self.magnet_timer)
        return data

    # ------------------------------------------------------------------
    # KOLISI
    # ------------------------------------------------------------------
    def check_wall_collision(self):
        if not self.alive:
            return False
        col, row = self.head
        collide = (col < 0 or col >= GRID_COLS or
                   row < 0 or row >= GRID_ROWS)
        if collide and not self.shield_active:
            self.alive = False
        return collide

    def check_self_collision(self):
        if not self.alive:
            return False
        for seg in self.body[1:]:
            if seg == self.head:
                if self.shield_active:
                    return False  # shield mencegah mati
                self.alive = False
                return True
        return False

    def check_food_collision(self, food_pos):
        if not self.alive:
            return False
        return self.head == food_pos

    def occupies(self, grid_pos):
        if not self.alive:
            return False
        return self.head == grid_pos or any(seg == grid_pos for seg in self.body)

    def get_all_positions(self):
        return [list(self.head)] + [list(seg) for seg in self.body]

    # ------------------------------------------------------------------
    # RENDER
    # ------------------------------------------------------------------
    def draw(self, surface):
        import pygame
        shield_glow = self.shield_active

        # --- Badan ---
        for i, seg in enumerate(self.body):
            x = seg[0] * CELL_SIZE
            y = HEADER_HEIGHT + seg[1] * CELL_SIZE
            shade = 1.0 - (i / max(len(self.body), 1)) * 0.4
            color = (
                int(WARNA_ULAR_BADAN[0] * shade),
                int(WARNA_ULAR_BADAN[1] * shade),
                int(WARNA_ULAR_BADAN[2] * shade),
            )
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(surface, color, rect, border_radius=9)
            pygame.draw.rect(surface, (35, 140, 60), rect, width=2, border_radius=9)

        # --- Kepala ---
        head_x = self.head[0] * CELL_SIZE
        head_y = HEADER_HEIGHT + self.head[1] * CELL_SIZE
        head_rect = pygame.Rect(head_x, head_y, CELL_SIZE, CELL_SIZE)

        head_color = WARNA_ULAR_KEPALA
        if self.speed_boost_active:
            head_color = (255, 200, 60)  # kuning saat speed boost

        pygame.draw.rect(surface, head_color, head_rect, border_radius=9)
        pygame.draw.rect(surface, (25, 130, 50), head_rect, width=2, border_radius=9)

        # Efek glow jika shield aktif
        if shield_glow:
            glow = pygame.Surface((CELL_SIZE + 8, CELL_SIZE + 8), pygame.SRCALPHA)
            pygame.draw.rect(glow, (*WARNA_MATA, 80),
                             glow.get_rect(), border_radius=12)
            surface.blit(glow, (head_x - 4, head_y - 4))

        # Mata & pupil
        eye_offset = self._get_eye_offsets(self.direction)
        for ex, ey in eye_offset:
            cx = head_x + CELL_SIZE // 2 + ex
            cy = head_y + CELL_SIZE // 2 + ey
            pygame.draw.circle(surface, WARNA_MATA, (cx, cy), 4)
            px = cx + self.direction[0]
            py = cy + self.direction[1]
            pygame.draw.circle(surface, WARNA_PUPIL, (px, py), 2)

        # Lidah
        tongue_x = head_x + CELL_SIZE // 2 + self.direction[0] * (CELL_SIZE // 2 + 2)
        tongue_y = head_y + CELL_SIZE // 2 + self.direction[1] * (CELL_SIZE // 2 + 2)
        pygame.draw.circle(surface, WARNA_LIDAH, (int(tongue_x), int(tongue_y)), 2)

    @staticmethod
    def _get_eye_offsets(direction):
        if direction == DIR_KANAN:
            return [(5, -4), (5, 4)]
        if direction == DIR_KIRI:
            return [(-5, -4), (-5, 4)]
        if direction == DIR_ATAS:
            return [(-4, -5), (4, -5)]
        if direction == DIR_BAWAH:
            return [(-4, 5), (4, 5)]
        return [(5, -4), (5, 4)]