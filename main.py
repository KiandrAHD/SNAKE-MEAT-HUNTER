"""
SNAKE & MEAT HUNTER
===================
Game desktop klasik "Snake" dengan variasi makanan (Daging Biasa & Daging Super/Emas).
Dibuat menggunakan Python + Pygame, sepenuhnya procedural vector graphics (tanpa aset eksternal).

Arsitektur: Object-Oriented Programming (OOP) / Clean Architecture.
Kelas utama:
  - Snake       : Mengelola posisi, arah, input buffer, pertumbuhan, dan deteksi tabrakan.
  - Food        : Makanan dasar (Daging Biasa).
  - SuperFood   : Makanan spesial (Daging Super/Emas) dengan lifetime.
  - FoodManager : Mengelola spawning makanan dengan validasi posisi.
  - Scoreboard  : Mengelola skor, high score persisten, dan render UI.
  - Game        : Mengelola game loop, state machine, event, update, dan rendering.

Cara menjalankan:
    python main.py

Kontrol:
    - Panah Atas/Bawah/Kiri/Kanan atau W/A/S/D untuk menggerakkan cacing.
    - P / ESC untuk pause.
    - R / Enter untuk restart saat game over.
    - ESC untuk kembali ke menu.
"""

import sys
import random
import os

# --- Cek ketersediaan pygame dengan pesan yang ramah -------------------------
try:
    import pygame
except ImportError as e:
    print("=" * 60)
    print("ERROR: Library 'pygame' tidak ditemukan.")
    print("Silakan install terlebih dahulu dengan perintah:")
    print("    pip install pygame")
    print("=" * 60)
    sys.exit(1)


# =============================================================================
# KONSTANTA GLOBAL
# =============================================================================
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Board (area permainan) berada di bawah header bar.
HEADER_HEIGHT = 60
BOARD_WIDTH = SCREEN_WIDTH          # 800
BOARD_HEIGHT = SCREEN_HEIGHT - HEADER_HEIGHT  # 540

CELL_SIZE = 20
GRID_COLS = BOARD_WIDTH // CELL_SIZE    # 40 kolom
GRID_ROWS = BOARD_HEIGHT // CELL_SIZE   # 27 baris (540/20 = 27)

FPS = 60
BASE_SPEED = 6.7          # Langkah dasar per detik
SPEED_INCREMENT = 0.35    # Tambahan kecepatan per interval skor
DIFFICULTY_INTERVAL = 20  # Kecepatan bertambah setiap N poin
MAX_SPEED = 18.67         # Kecepatan maksimal

# Warna (RGB)
COLOR_BG        = (18, 25, 35)        # Dark slate
COLOR_GRID      = (28, 38, 52)        # Grid halus
COLOR_HEADER_BG = (10, 14, 20)
COLOR_HEADER_BORDER = (60, 75, 95)

COLOR_SNAKE_HEAD = (40, 180, 70)
COLOR_SNAKE_BODY = (55, 205, 90)
COLOR_SNAKE_EYE  = (255, 255, 255)
COLOR_SNAKE_PUPIL = (20, 20, 20)
COLOR_SNAKE_TONGUE = (255, 60, 60)

COLOR_FOOD        = (220, 45, 45)      # Daging biasa (merah)
COLOR_FOOD_HIGHLT = (255, 120, 120)
COLOR_FOOD_SHADOW = (150, 20, 20)
COLOR_SUPERFOOD   = (255, 200, 40)     # Daging super/emas
COLOR_SUPER_GLOW  = (255, 235, 150)
COLOR_SUPER_SHADOW= (180, 130, 0)

COLOR_TEXT_WHITE = (230, 235, 240)
COLOR_TEXT_YELLOW = (255, 230, 120)
COLOR_TEXT_RED    = (255, 100, 100)
COLOR_TEXT_GREEN  = (120, 230, 140)

# Arah
DIR_UP    = (0, -1)
DIR_DOWN  = (0, 1)
DIR_LEFT  = (-1, 0)
DIR_RIGHT = (1, 0)

# State Machine
STATE_MENU     = "menu"
STATE_PLAYING  = "playing"
STATE_PAUSED   = "paused"
STATE_GAMEOVER = "gameover"

# Makanan
FOOD_POINTS = 10
SUPERFOOD_POINTS = 30
SUPERFOOD_LIFETIME = 7.0          # detik
SUPERFOOD_SCORE_TRIGGER = 100     # Muncul setiap kelipatan skor ini
SUPERFOOD_MAX_ALIVE = 1           # Maksimal super food aktif di layar


# =============================================================================
# KLAS UTILITAS
# =============================================================================
class Direction:
    """Helper untuk validasi arah dan mencegah pembalikan 180 derajat."""

    @staticmethod
    def is_opposite(a, b):
        """Periksa apakah dua arah saling berlawanan (180 derajat)."""
        return (a[0] == -b[0] and a[1] == -b[1])

    @staticmethod
    def from_key(key):
        """
        Konversi tombol pygame menjadi vektor arah.
        Mengembalikan None jika tombol bukan tombol arah.
        """
        if key in (pygame.K_UP, pygame.K_w):
            return DIR_UP
        if key in (pygame.K_DOWN, pygame.K_s):
            return DIR_DOWN
        if key in (pygame.K_LEFT, pygame.K_a):
            return DIR_LEFT
        if key in (pygame.K_RIGHT, pygame.K_d):
            return DIR_RIGHT
        return None


# =============================================================================
# KLAS SNAKE
# =============================================================================
class Snake:
    """
    Mengelola seluruh perilaku cacing: posisi, arah, input buffer,
    pertumbuhan panjang, dan deteksi tabrakan dengan tubuh sendiri.

    Desain Anti-Bug Self-Collision Instan:
    - Input dari pemain dimasukkan ke dalam buffer (key queue).
    - Saat update(), setiap arah dalam buffer diproses secara berurutan.
    - Sebuah arah baru hanya diterima jika TIDAK berlawanan dengan
      arah terakhir yang valid dalam buffer (bukan hanya arah head saat ini).
      Dengan begitu, menekan 'Atas' lalu 'Kiri' saat berjalan ke kanan
      tidak akan menimpa head ke arah kiri (yang menyebabkan mati sendiri).
    """

    def __init__(self, start_col, start_row, start_dir=DIR_RIGHT):
        # Posisi dalam koordinat grid
        self.head = [start_col, start_row]
        # Badan: daftar koordinat grid; segmen pertama adalah "leher".
        # Awalnya 3 segmen ke arah kiri dari kepala.
        self.body = [
            [start_col - 1, start_row],
            [start_col - 2, start_row],
            [start_col - 3, start_row],
        ]
        self.direction = start_dir
        self.input_buffer = []      # Key queue / input buffer
        self.grow_pending = 0       # Jumlah segmen yang harus ditambah
        self.alive = True

    # ------------------------------------------------------------------
    def reset(self, start_col, start_row, start_dir=DIR_RIGHT):
        """Reset cacing ke kondisi awal (untuk restart bersih)."""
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

    # ------------------------------------------------------------------
    def change_direction(self, new_dir):
        """
        Masukkan arah baru ke input buffer (key queue).
        Validasi dilakukan saat proses update() agar urutan input
        tidak membalik arah 180 derajat secara instan.

        Args:
            new_dir (tuple): Vektor arah baru (dx, dy).
        """
        # Cegah buffer tumbuh tak terkendali (batasi panjang maksimal).
        if len(self.input_buffer) >= 4:
            return

        # Arah terakhir yang valid (terakhir di buffer, atau arah saat ini
        # jika buffer kosong) menjadi patokan validasi anti-180.
        last_valid = self.input_buffer[-1] if self.input_buffer else self.direction

        # Tolak jika arah baru berlawanan 180 derajat dengan arah terakhir valid.
        if Direction.is_opposite(new_dir, last_valid):
            return

        # Tolak jika arah baru sama dengan arah terakhir valid (tidak berguna).
        if new_dir == last_valid:
            return

        self.input_buffer.append(new_dir)

    # ------------------------------------------------------------------
    def queue_growth(self, amount=1):
        """Tambahkan jumlah segmen pertumbuhan."""
        self.grow_pending += amount

    # ------------------------------------------------------------------
    def update(self):
        """
        Proses satu langkah gerakan cacing:
        1. Ambil arah berikutnya dari buffer (jika ada).
        2. Perbarui posisi head.
        3. Geser badan.
        4. Tangani pertumbuhan (grow_pending).
        """
        if not self.alive:
            return

        # Ambil arah terbaru dari input buffer jika ada.
        if self.input_buffer:
            self.direction = self.input_buffer.pop(0)

        # 1. Posisi baru kepala.
        new_head = [
            self.head[0] + self.direction[0],
            self.head[1] + self.direction[1],
        ]

        # 2. Geser badan: masukkan head lama ke depan body.
        self.body.insert(0, list(self.head))
        self.head = new_head

        # 3. Tangani pertumbuhan.
        if self.grow_pending > 0:
            # Jika masih ada anti-pertumbuhan (tumbuh), jangan buang ekor.
            self.grow_pending -= 1
        else:
            # Buang segmen ekor (badan bergerak maju).
            self.body.pop()

    # ------------------------------------------------------------------
    def check_wall_collision(self):
        """Periksa apakah kepala menabrak dinding pembatas board."""
        if not self.alive:
            return False
        col, row = self.head
        collide = (col < 0 or col >= GRID_COLS or
                   row < 0 or row >= GRID_ROWS)
        if collide:
            self.alive = False
        return collide

    # ------------------------------------------------------------------
    def check_self_collision(self):
        """Periksa apakah kepala menabrak segmen tubuh sendiri."""
        if not self.alive:
            return False
        # Kepala tidak menabrak segmen yang baru saja ditinggalkan (body[0]).
        # Periksa mulai dari segmen kedua ke belakang.
        for seg in self.body[1:]:
            if seg == self.head:
                self.alive = False
                return True
        return False

    # ------------------------------------------------------------------
    def check_food_collision(self, food_pos):
        """Periksa apakah kepala berada di posisi makanan."""
        if not self.alive:
            return False
        return self.head == food_pos

    # ------------------------------------------------------------------
    def occupies(self, grid_pos):
        """Periksa apakah suatu koordinat grid ditempati oleh cacing."""
        if not self.alive:
            return False
        if self.head == grid_pos:
            return True
        return any(seg == grid_pos for seg in self.body)

    # ------------------------------------------------------------------
    def get_all_positions(self):
        """Kembalikan seluruh koordinat yang ditempati cacing (head + body)."""
        return [list(self.head)] + [list(seg) for seg in self.body]

    # ------------------------------------------------------------------
    def draw(self, surface):
        """
        Gambar cacing di layar.
        Kepala digambar dengan mata sederhana, badan dengan gradasi hijau.
        """
        # 1. Gambar badan terlebih dahulu (di bawah kepala).
        body_color = COLOR_SNAKE_BODY
        for i, seg in enumerate(self.body):
            x = seg[0] * CELL_SIZE
            y = HEADER_HEIGHT + seg[1] * CELL_SIZE

            # Gradasi: semakin dekat ke ekor, warna sedikit lebih gelap.
            shade_factor = 1.0 - (i / max(len(self.body), 1)) * 0.4
            color = (
                int(body_color[0] * shade_factor),
                int(body_color[1] * shade_factor),
                int(body_color[2] * shade_factor),
            )

            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            # Gambar segmen sebagai lingkaran melingkar agar terlihat natural.
            pygame.draw.rect(surface, color, rect, border_radius=9)

            # Garis batas halus pada setiap segmen.
            pygame.draw.rect(surface, (35, 140, 60), rect, width=2, border_radius=9)

        # 2. Gambar kepala.
        head_x = self.head[0] * CELL_SIZE
        head_y = HEADER_HEIGHT + self.head[1] * CELL_SIZE
        head_rect = pygame.Rect(head_x, head_y, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(surface, COLOR_SNAKE_HEAD, head_rect, border_radius=9)
        pygame.draw.rect(surface, (25, 130, 50), head_rect, width=2, border_radius=9)

        # 3. Mata dan detail kecil (sesuaikan dengan arah).
        eye_offset = self._get_eye_offsets(self.direction)
        eye_color = COLOR_SNAKE_EYE
        pupil_color = COLOR_SNAKE_PUPIL

        for ex, ey in eye_offset:
            # Mata putih.
            cx = head_x + CELL_SIZE // 2 + ex
            cy = head_y + CELL_SIZE // 2 + ey
            pygame.draw.circle(surface, eye_color, (cx, cy), 4)
            # Pupil.
            px = cx + self.direction[0] * 1
            py = cy + self.direction[1] * 1
            pygame.draw.circle(surface, pupil_color, (px, py), 2)

        # Lidah kecil di depan kepala.
        tongue_x = head_x + CELL_SIZE // 2 + self.direction[0] * (CELL_SIZE // 2 + 2)
        tongue_y = head_y + CELL_SIZE // 2 + self.direction[1] * (CELL_SIZE // 2 + 2)
        pygame.draw.circle(surface, COLOR_SNAKE_TONGUE, (int(tongue_x), int(tongue_y)), 2)

    # ------------------------------------------------------------------
    @staticmethod
    def _get_eye_offsets(direction):
        """
        Kembalikan offset posisi mata relatif terhadap pusat kepala,
        tergantung arah gerakan cacing.
        """
        if direction == DIR_RIGHT:
            return [(5, -4), (5, 4)]
        if direction == DIR_LEFT:
            return [(-5, -4), (-5, 4)]
        if direction == DIR_UP:
            return [(-4, -5), (4, -5)]
        if direction == DIR_DOWN:
            return [(-4, 5), (4, 5)]
        return [(5, -4), (5, 4)]


# =============================================================================
# KLAS FOOD (DASAR)
# =============================================================================
class Food:
    """
    Makanan dasar: Daging Biasa (merah).
    Memberikan +10 poin dan +1 panjang ketika dimakan.
    """

    def __init__(self, col, row):
        self.col = col
        self.row = row
        self.points = FOOD_POINTS
        self.is_super = False

    @property
    def grid_pos(self):
        """Koordinat grid (list [kolom, baris])."""
        return [self.col, self.row]

    # ------------------------------------------------------------------
    def draw(self, surface):
        """Gambar daging biasa sebagai lingkaran merah dengan detail kecil."""
        x = self.col * CELL_SIZE + CELL_SIZE // 2
        y = HEADER_HEIGHT + self.row * CELL_SIZE + CELL_SIZE // 2

        # Bayangan tipis.
        shadow = pygame.Rect(self.col * CELL_SIZE + 2,
                             HEADER_HEIGHT + self.row * CELL_SIZE + 2,
                             CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.ellipse(surface, COLOR_FOOD_SHADOW, shadow)

        # Bola daging utama.
        radius = CELL_SIZE // 2 - 3
        pygame.draw.circle(surface, COLOR_FOOD, (x, y), radius)

        # Highlight untuk kesan berkilau.
        highlight = pygame.Rect(x - radius // 2, y - radius // 2 + 1,
                                radius, radius // 2)
        pygame.draw.ellipse(surface, COLOR_FOOD_HIGHLT, highlight)

        # "Tulang" kecil di tengah untuk kesan daging.
        bone_color = (230, 230, 230)
        pygame.draw.line(surface, bone_color,
                         (x - 3, y + 3), (x + 3, y - 3), 2)
        pygame.draw.circle(surface, bone_color, (x - 3, y + 3), 2)
        pygame.draw.circle(surface, bone_color, (x + 3, y - 3), 2)


# =============================================================================
# KLAS SUPERFOOD (EKSTENSI FOOD)
# =============================================================================
class SuperFood(Food):
    """
    Daging Super/Emas: makanan spesial dengan nilai tinggi.
    - Memberikan +30 poin.
    - Memiliki lifetime (timer) selama 7 detik sebelum menghilang.
    - Berkedip saat hampir habis waktunya.
    """

    def __init__(self, col, row, lifetime=SUPERFOOD_LIFETIME):
        super().__init__(col, row)
        self.points = SUPERFOOD_POINTS
        self.is_super = True
        self.lifetime = lifetime          # detik tersisa
        self.max_lifetime = lifetime

    # ------------------------------------------------------------------
    def update(self, dt):
        """Kurangi lifetime berdasarkan delta waktu (detik)."""
        self.lifetime -= dt

    # ------------------------------------------------------------------
    def is_expired(self):
        """Periksa apakah super food sudah kedaluwarsa."""
        return self.lifetime <= 0.0

    # ------------------------------------------------------------------
    def _is_blinking(self):
        """Periksa apakah super food dalam mode blink (hampir habis)."""
        return self.lifetime < self.max_lifetime * 0.3

    # ------------------------------------------------------------------
    def draw(self, surface):
        """Gambar daging super/emas dengan efek glow dan blink."""
        x = self.col * CELL_SIZE + CELL_SIZE // 2
        y = HEADER_HEIGHT + self.row * CELL_SIZE + CELL_SIZE // 2

        # Efek blink: hilang-timbul saat hampir habis waktunya.
        blink_off = False
        if self._is_blinking():
            blink_off = (int(self.lifetime * 8) % 2 == 0)

        if blink_off:
            return

        # Efek glow (lingkaran lembut di belakang).
        glow_radius = CELL_SIZE // 2 + 4
        glow = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*COLOR_SUPER_GLOW, 90),
                           (glow_radius, glow_radius), glow_radius)
        surface.blit(glow, (x - glow_radius, y - glow_radius))

        # Bayangan.
        shadow = pygame.Rect(self.col * CELL_SIZE + 2,
                             HEADER_HEIGHT + self.row * CELL_SIZE + 2,
                             CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.ellipse(surface, COLOR_SUPER_SHADOW, shadow)

        # Bola emas utama.
        radius = CELL_SIZE // 2 - 3
        pygame.draw.circle(surface, COLOR_SUPERFOOD, (x, y), radius)

        # Kilau highlight.
        highlight = pygame.Rect(x - radius // 2, y - radius // 2 + 1,
                                radius, radius // 2)
        pygame.draw.ellipse(surface, COLOR_SUPER_GLOW, highlight)

        # Bintang kecil di tengah.
        star_color = (255, 255, 255)
        pygame.draw.circle(surface, star_color, (x, y - 1), 2)

        # Indikator waktu (progress bar kecil di bawah bola).
        if self.lifetime > 0:
            bar_width = CELL_SIZE - 6
            bar_x = self.col * CELL_SIZE + 3
            bar_y = HEADER_HEIGHT + self.row * CELL_SIZE + CELL_SIZE - 5
            remain = max(0.0, self.lifetime / self.max_lifetime)
            fill_width = int(bar_width * remain)

            pygame.draw.rect(surface, (60, 60, 60),
                             (bar_x, bar_y, bar_width, 3), border_radius=1)
            if fill_width > 0:
                pygame.draw.rect(surface, (255, 255, 255),
                                 (bar_x, bar_y, fill_width, 3), border_radius=1)


# =============================================================================
# KLAS FOOD MANAGER
# =============================================================================
class FoodManager:
    """
    Mengelola semua makanan di papan:
    - Spawn makanan biasa (daging) di posisi acak yang valid.
    - Mengatur kemunculan super food (emas) secara berkala.
    - Validasi: posisi makanan tidak boleh menimpa tubuh cacing/makanan lain.
    - Update lifetime super food dan hapus jika kedaluwarsa.
    """

    def __init__(self, snake_ref):
        self.snake = snake_ref
        self.foods = []           # Daftar Food biasa
        self.super_food = None    # Satu SuperFood aktif (atau None)
        self.spawned_super_scores = set()  # Skor kelipatan yang sudah memicu
        self.total_score_for_spawn = 0     # Skor terakhir yang diketahui (untuk trigger)

    # ------------------------------------------------------------------
    def reset(self):
        """Reset semua makanan (untuk restart bersih)."""
        self.foods = []
        self.super_food = None
        self.spawned_super_scores = set()
        self.total_score_for_spawn = 0

    # ------------------------------------------------------------------
    def _get_random_free_cell(self, occupied_cells):
        """
        Cari koordinat grid acak yang TIDAK ada di dalam occupied_cells.
        Mengembalikan [col, row] atau None jika papan penuh.
        """
        free_cells = []
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                if [col, row] not in occupied_cells:
                    free_cells.append([col, row])

        if not free_cells:
            return None

        return random.choice(free_cells)

    # ------------------------------------------------------------------
    def spawn_food(self, count=1):
        """Spawn makanan biasa sebanyak `count` di posisi acak yang valid."""
        for _ in range(count):
            occupied = self._get_current_occupied_cells()
            cell = self._get_random_free_cell(occupied)
            if cell is None:
                # Papan penuh, tidak bisa spawn lagi.
                break
            self.foods.append(Food(cell[0], cell[1]))

    # ------------------------------------------------------------------
    def ensure_food_available(self, desired_count=1):
        """Pastikan setidaknya `desired_count` makanan biasa tersedia."""
        while len(self.foods) < desired_count:
            occupied = self._get_current_occupied_cells()
            cell = self._get_random_free_cell(occupied)
            if cell is None:
                break
            self.foods.append(Food(cell[0], cell[1]))

    # ------------------------------------------------------------------
    def maybe_spawn_super_food(self, current_score):
        """
        Munculkan super food jika skor sudah melewati kelipatan tertentu
        dan belum ada super food aktif di layar.
        """
        # Tentukan kelipatan skor saat ini.
        trigger_level = current_score // SUPERFOOD_SCORE_TRIGGER

        # Spawn jika sudah mencapai level baru dan belum pernah memicu level ini.
        if (trigger_level > 0 and
                trigger_level not in self.spawned_super_scores and
                self.super_food is None):

            occupied = self._get_current_occupied_cells()
            cell = self._get_random_free_cell(occupied)
            if cell is not None:
                self.super_food = SuperFood(cell[0], cell[1])
                self.spawned_super_scores.add(trigger_level)

    # ------------------------------------------------------------------
    def update(self, dt, current_score):
        """
        Update semua makanan setiap frame:
        - Kurangi lifetime super food.
        - Hapus super food yang kedaluwarsa.
        - Pastikan makanan biasa selalu tersedia.
        - Cek apakah perlu memunculkan super food baru.
        """
        # Update super food lifetime.
        if self.super_food is not None:
            self.super_food.update(dt)
            if self.super_food.is_expired():
                # Super food hilang karena lifetime habis.
                self.super_food = None

        # Spawn super food jika kondisi terpenuhi.
        self.maybe_spawn_super_food(current_score)

        # Pastikan selalu ada minimal 1 makanan biasa di papan.
        self.ensure_food_available(1)

    # ------------------------------------------------------------------
    def check_eat(self, head_pos):
        """
        Periksa apakah kepala cacing memakan makanan.
        Kembalikan poin yang didapat (atau 0 jika tidak makan).
        """
        points = 0

        # 1. Periksa makanan biasa.
        for food in self.foods[:]:
            if food.grid_pos == head_pos:
                self.foods.remove(food)
                points += food.points
                # Ganti dengan makanan baru di posisi lain.
                self.spawn_food(1)

        # 2. Periksa super food.
        if self.super_food is not None and self.super_food.grid_pos == head_pos:
            points += self.super_food.points
            self.super_food = None

        return points

    # ------------------------------------------------------------------
    def _get_current_occupied_cells(self):
        """Kumpulkan semua sel yang ditempati cacing + makanan lain."""
        occupied = self.snake.get_all_positions()

        # Makanan biasa yang sudah ada.
        for food in self.foods:
            occupied.append(food.grid_pos)

        # Super food yang sudah ada.
        if self.super_food is not None:
            occupied.append(self.super_food.grid_pos)

        return occupied

    # ------------------------------------------------------------------
    def draw(self, surface):
        """Gambar semua makanan di papan."""
        # Super food digambar terlebih dahulu (di bawah makanan biasa agar
        # tidak tertutup visual).
        if self.super_food is not None:
            self.super_food.draw(surface)

        for food in self.foods:
            food.draw(surface)


# =============================================================================
# KLAS SCOREBOARD
# =============================================================================
class Scoreboard:
    """
    Mengelola skor, high score persisten (file highscore.txt), dan render UI.
    """

    HIGHSCORE_FILE = "highscore.txt"

    def __init__(self):
        self.current_score = 0
        self.high_score = self._load_high_score()

    # ------------------------------------------------------------------
    def reset_score(self):
        """Reset skor saat ini menjadi 0 (untuk restart)."""
        self.current_score = 0

    # ------------------------------------------------------------------
    def add_score(self, points):
        """Tambahkan poin ke skor saat ini."""
        self.current_score += points

    # ------------------------------------------------------------------
    def update_high_score(self):
        """
        Perbarui high score jika skor saat ini lebih tinggi.
        Simpan ke file secara aman dengan try-except-finally.
        """
        if self.current_score > self.high_score:
            self.high_score = self.current_score
            self._save_high_score(self.high_score)

    # ------------------------------------------------------------------
    @staticmethod
    def _load_high_score():
        """
        Muat high score dari file highscore.txt.
        Mengembalikan 0 jika file tidak ada atau rusak.
        """
        high = 0
        file_handle = None
        try:
            file_handle = open(Scoreboard.HIGHSCORE_FILE, "r")
            content = file_handle.read().strip()
            if content:
                high = int(content)
        except (FileNotFoundError, ValueError, OSError):
            # File tidak ada, atau isinya bukan angka valid.
            high = 0
        finally:
            if file_handle is not None:
                file_handle.close()
        return max(0, high)

    # ------------------------------------------------------------------
    @staticmethod
    def _save_high_score(value):
        """
        Simpan high score ke file highscore.txt secara aman.
        Jika gagal, abaikan (permainan tetap berjalan).
        """
        file_handle = None
        try:
            file_handle = open(Scoreboard.HIGHSCORE_FILE, "w")
            file_handle.write(str(value))
            file_handle.flush()
        except OSError:
            # Gagal menulis file. Permainan tetap berjalan tanpa error.
            pass
        finally:
            if file_handle is not None:
                file_handle.close()

    # ------------------------------------------------------------------
    def draw(self, surface, font, state):
        """Render header bar UI dengan skor, high score, dan petunjuk."""
        # Latar belakang header.
        header_rect = pygame.Rect(0, 0, SCREEN_WIDTH, HEADER_HEIGHT)
        pygame.draw.rect(surface, COLOR_HEADER_BG, header_rect)
        pygame.draw.line(surface, COLOR_HEADER_BORDER,
                         (0, HEADER_HEIGHT - 1),
                         (SCREEN_WIDTH, HEADER_HEIGHT - 1), 2)

        # Judul game di kiri.
        title_surf = font.render("SNAKE & MEAT HUNTER", True, COLOR_TEXT_GREEN)
        surface.blit(title_surf, (15, 8))

        # Skor dan High Score di tengah.
        score_text = f"SCORE: {self.current_score}"
        score_surf = font.render(score_text, True, COLOR_TEXT_WHITE)
        surface.blit(score_surf, (SCREEN_WIDTH // 2 - score_surf.get_width() // 2, 8))

        high_text = f"HIGH SCORE: {self.high_score}"
        high_surf = font.render(high_text, True, COLOR_TEXT_YELLOW)
        surface.blit(high_surf, (SCREEN_WIDTH // 2 - high_surf.get_width() // 2, 30))

        # Petunjuk kontrol di kanan (tergantung state).
        if state == STATE_PLAYING:
            hint = "P: Pause   ESC: Menu"
        elif state == STATE_PAUSED:
            hint = "P: Resume   ESC: Menu"
        else:
            hint = ""

        if hint:
            hint_surf = font.render(hint, True, COLOR_TEXT_WHITE)
            surface.blit(hint_surf, (SCREEN_WIDTH - hint_surf.get_width() - 15, 20))

    # ------------------------------------------------------------------
    def draw_game_over(self, surface, game_font, big_font):
        """Render layar game over (skor akhir + instruksi restart)."""
        overlay = pygame.Surface((SCREEN_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surface.blit(overlay, (0, HEADER_HEIGHT))

        center_x = SCREEN_WIDTH // 2
        center_y = HEADER_HEIGHT + BOARD_HEIGHT // 2

        # Judul Game Over.
        go_title = big_font.render("GAME OVER", True, COLOR_TEXT_RED)
        surface.blit(go_title, (center_x - go_title.get_width() // 2,
                                center_y - 80))

        # Skor akhir.
        score_text = game_font.render(f"Skor Akhir: {self.current_score}",
                                      True, COLOR_TEXT_WHITE)
        surface.blit(score_text, (center_x - score_text.get_width() // 2,
                                  center_y - 20))

        # High score.
        high_text = game_font.render(f"High Score: {self.high_score}",
                                     True, COLOR_TEXT_YELLOW)
        surface.blit(high_text, (center_x - high_text.get_width() // 2,
                                 center_y + 15))

        # Instruksi restart.
        restart_text = game_font.render("Tekan R / Enter untuk Restart   |   ESC untuk Menu",
                                        True, COLOR_TEXT_GREEN)
        surface.blit(restart_text, (center_x - restart_text.get_width() // 2,
                                    center_y + 60))

    # ------------------------------------------------------------------
    def draw_pause(self, surface, game_font):
        """Render overlay pause."""
        overlay = pygame.Surface((SCREEN_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        surface.blit(overlay, (0, HEADER_HEIGHT))

        center_x = SCREEN_WIDTH // 2
        center_y = HEADER_HEIGHT + BOARD_HEIGHT // 2

        pause_text = game_font.render("PAUSED", True, COLOR_TEXT_WHITE)
        surface.blit(pause_text, (center_x - pause_text.get_width() // 2,
                                  center_y - 20))

        resume_text = game_font.render("Tekan P untuk Lanjut", True, COLOR_TEXT_GREEN)
        surface.blit(resume_text, (center_x - resume_text.get_width() // 2,
                                   center_y + 20))

    # ------------------------------------------------------------------
    def draw_menu(self, surface, game_font, big_font):
        """Render menu utama."""
        overlay = pygame.Surface((SCREEN_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        surface.blit(overlay, (0, HEADER_HEIGHT))

        center_x = SCREEN_WIDTH // 2
        center_y = HEADER_HEIGHT + BOARD_HEIGHT // 2

        # Judul besar.
        title = big_font.render("SNAKE & MEAT HUNTER", True, COLOR_TEXT_GREEN)
        surface.blit(title, (center_x - title.get_width() // 2,
                             center_y - 100))

        # Deskripsi singkat.
        desc = game_font.render("Makan daging merah (+10) dan daging emas (+30)!",
                                True, COLOR_TEXT_WHITE)
        surface.blit(desc, (center_x - desc.get_width() // 2,
                            center_y - 40))

        # Kontrol.
        controls = [
            "Kontrol: Panah / W A S D",
            "P: Pause",
            "R / Enter: Restart saat Game Over",
        ]
        for i, line in enumerate(controls):
            text_surf = game_font.render(line, True, COLOR_TEXT_YELLOW)
            surface.blit(text_surf,
                         (center_x - text_surf.get_width() // 2,
                          center_y + 10 + i * 28))

        # Mulai.
        start_text = game_font.render("Tekan ENTER / SPASI untuk Mulai",
                                      True, COLOR_TEXT_GREEN)
        surface.blit(start_text, (center_x - start_text.get_width() // 2,
                                  center_y + 110))


# =============================================================================
# KLAS GAME (INTI)
# =============================================================================
class Game:
    """
    Kelas utama yang mengelola seluruh game loop:
    - Inisialisasi Pygame.
    - State Machine (Menu, Playing, Paused, Game Over).
    - Event handling dan input.
    - Update logika + Dynamic Difficulty Scaling.
    - Rendering semua elemen.
    """

    def __init__(self):
        pygame.init()

        # Atribut window.
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake & Meat Hunter")
        self.clock = pygame.time.Clock()

        # Font.
        try:
            self.font_small = pygame.font.SysFont("consolas", 16)
            self.font_medium = pygame.font.SysFont("consolas", 22)
            self.font_big = pygame.font.SysFont("consolas", 48)
        except Exception:
            # Fallback ke font default jika SysFont gagal.
            self.font_small = pygame.font.Font(None, 18)
            self.font_medium = pygame.font.Font(None, 26)
            self.font_big = pygame.font.Font(None, 60)

        # State.
        self.state = STATE_MENU

        # Posisi awal cacing (tengah board).
        start_col = GRID_COLS // 2
        start_row = GRID_ROWS // 2

        # Objek-objek game.
        self.snake = Snake(start_col, start_row)
        self.food_manager = FoodManager(self.snake)
        self.scoreboard = Scoreboard()

        # Kecepatan langkah per detik (Dynamic Difficulty Scaling).
        self.speed = BASE_SPEED
        self.move_timer = 0.0      # Akumulator waktu untuk pergerakan.
        self.running = True

        # Spawn makanan awal.
        self._init_new_game()

    # ------------------------------------------------------------------
    def _init_new_game(self):
        """Siapkan kondisi awal untuk permainan baru (atau restart)."""
        # Reset posisi cacing ke tengah.
        start_col = GRID_COLS // 2
        start_row = GRID_ROWS // 2
        self.snake.reset(start_col, start_row)

        # Reset food manager.
        self.food_manager.reset()

        # Reset skor.
        self.scoreboard.reset_score()

        # Reset kecepatan ke basis.
        self.speed = BASE_SPEED
        self.move_timer = 0.0

        # Spawn makanan awal.
        self.food_manager.spawn_food(2)
        self.food_manager.ensure_food_available(2)

    # ------------------------------------------------------------------
    def _update_speed(self):
        """
        Dynamic Difficulty Scaling:
        Kecepatan meningkat seiring bertambahnya skor, hingga batas maksimal.
        """
        increments = self.scoreboard.current_score // DIFFICULTY_INTERVAL
        new_speed = BASE_SPEED + increments * SPEED_INCREMENT
        self.speed = min(new_speed, MAX_SPEED)

    # ------------------------------------------------------------------
    def run(self):
        """Main game loop (berjalan sampai window ditutup)."""
        while self.running:
            # Hitung delta time (dalam detik), cap pada max 0.05s untuk
            # menghindari lompatan besar saat tab berpindah.
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.05)

            # 1. Proses event.
            self._handle_events()

            # 2. Update logika (hanya jika sedang bermain).
            if self.state == STATE_PLAYING:
                self._update(dt)

            # 3. Render semua objek.
            self._render()

            # 4. Update display.
            pygame.display.flip()

        # Bersihkan Pygame secara aman.
        self._quit_cleanly()

    # ------------------------------------------------------------------
    def _handle_events(self):
        """Proses semua event Pygame (quit, keyboard, dll)."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                # Penanganan bersih saat window ditutup.
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)

    # ------------------------------------------------------------------
    def _handle_keydown(self, key):
        """Proses input keyboard berdasarkan state saat ini."""
        # --- Tombol global ---
        if key == pygame.K_ESCAPE:
            if self.state == STATE_PLAYING or self.state == STATE_PAUSED:
                # Kembali ke menu dari permainan.
                self.state = STATE_MENU
            elif self.state == STATE_GAMEOVER:
                self.state = STATE_MENU
            return

        # --- State MENU ---
        if self.state == STATE_MENU:
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self._start_new_game()
            return

        # --- State PLAYING ---
        if self.state == STATE_PLAYING:
            # Arah gerakan.
            direction = Direction.from_key(key)
            if direction is not None:
                self.snake.change_direction(direction)
                return

            # Pause.
            if key == pygame.K_p:
                self.state = STATE_PAUSED
            return

        # --- State PAUSED ---
        if self.state == STATE_PAUSED:
            if key == pygame.K_p:
                # Resume permainan.
                self.state = STATE_PLAYING
            return

        # --- State GAMEOVER ---
        if self.state == STATE_GAMEOVER:
            if key in (pygame.K_r, pygame.K_RETURN, pygame.K_KP_ENTER):
                self._start_new_game()

    # ------------------------------------------------------------------
    def _start_new_game(self):
        """Mulai permainan baru dengan state bersih."""
        self._init_new_game()
        self.state = STATE_PLAYING

    # ------------------------------------------------------------------
    def _update(self, dt):
        """
        Update logika permainan setiap frame:
        - Pergerakan cacing berdasarkan timer.
        - Deteksi tabrakan.
        - Makan makanan.
        - Update skor & kecepatan.
        """
        # Akumulasi waktu untuk pergerakan.
        self.move_timer += dt

        # Hitung interval per langkah (detik per langkah).
        move_interval = 1.0 / self.speed

        # Proses maksimal beberapa langkah per frame untuk menghindari
        # akumulasi timer yang tidak terkendali.
        max_steps = 3
        steps = 0

        while self.move_timer >= move_interval and steps < max_steps:
            self.move_timer -= move_interval
            self._step()
            steps += 1

            # Jika cacing mati setelah satu langkah, hentikan loop.
            if not self.snake.alive:
                break

        # Update makanan setiap frame (lifetime super food memakai dt nyata).
        self.food_manager.update(dt, self.scoreboard.current_score)

    # ------------------------------------------------------------------
    def _step(self):
        """
        Jalankan satu langkah logika cacing:
        - Gerakkan cacing.
        - Deteksi tabrakan dinding & tubuh.
        - Deteksi makan.
        """
        # 1. Gerakkan cacing (proses input buffer + geser).
        self.snake.update()

        # 2. Deteksi tabrakan dinding.
        if self.snake.check_wall_collision():
            self._trigger_game_over()
            return

        # 3. Deteksi tabrakan tubuh sendiri.
        if self.snake.check_self_collision():
            self._trigger_game_over()
            return

        # 4. Deteksi makan.
        eaten_points = self.food_manager.check_eat(self.snake.head)
        if eaten_points > 0:
            # Tambah skor.
            self.scoreboard.add_score(eaten_points)

            # Tambah panjang cacing (1 segmen per makanan).
            # Super food juga memberi +1 panjang (bisa disesuaikan).
            self.snake.queue_growth(1)

            # Update kecepatan (dynamic difficulty).
            self._update_speed()

    # ------------------------------------------------------------------
    def _trigger_game_over(self):
        """Transisi ke state GAMEOVER dan simpan high score."""
        # Simpan high score jika rekor baru.
        self.scoreboard.update_high_score()

        # Ubah state.
        self.state = STATE_GAMEOVER

    # ------------------------------------------------------------------
    def _render(self):
        """Render semua elemen ke layar berdasarkan state."""

        # --- Latar belakang board (grid halus) ---
        self._draw_board_background()

        # --- Elemen yang selalu tampil di board ---
        if self.state == STATE_PLAYING or self.state == STATE_PAUSED:
            # Gambar makanan.
            self.food_manager.draw(self.screen)

            # Gambar cacing.
            self.snake.draw(self.screen)

        # --- Overlay sesuai state ---
        if self.state == STATE_MENU:
            self.scoreboard.draw_menu(self.screen, self.font_medium, self.font_big)

        if self.state == STATE_PAUSED:
            self.scoreboard.draw_pause(self.screen, self.font_medium)

        if self.state == STATE_GAMEOVER:
            self.scoreboard.draw_game_over(self.screen, self.font_medium, self.font_big)

        # --- Header bar (selalu tampil) ---
        self.scoreboard.draw(self.screen, self.font_small, self.state)

    # ------------------------------------------------------------------
    def _draw_board_background(self):
        """Gambar latar belakang board dengan pola grid halus."""
        # Latar dasar.
        self.screen.fill(COLOR_BG)

        # Pola grid halus (garis tipis).
        # Garis vertikal.
        for col in range(GRID_COLS + 1):
            x = col * CELL_SIZE
            pygame.draw.line(self.screen, COLOR_GRID,
                             (x, HEADER_HEIGHT),
                             (x, SCREEN_HEIGHT), 1)

        # Garis horizontal.
        for row in range(GRID_ROWS + 1):
            y = HEADER_HEIGHT + row * CELL_SIZE
            pygame.draw.line(self.screen, COLOR_GRID,
                             (0, y),
                             (SCREEN_WIDTH, y), 1)

        # Border halus di sekeliling board.
        pygame.draw.rect(self.screen, COLOR_HEADER_BORDER,
                         (0, HEADER_HEIGHT, SCREEN_WIDTH, BOARD_HEIGHT), 2)

    # ------------------------------------------------------------------
    def _quit_cleanly(self):
        """Bersihkan Pygame dan keluar dengan bersih."""
        pygame.quit()
        sys.exit(0)


# =============================================================================
# ENTRY POINT
# =============================================================================
def main():
    """
    Fungsi utama program.
    Membuat instance Game dan menjalankan game loop-nya.
    """
    game = Game()
    game.run()


# Jalankan game hanya jika file ini dieksekusi langsung.
if __name__ == "__main__":
    main()