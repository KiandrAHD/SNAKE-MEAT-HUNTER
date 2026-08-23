"""
MODUL KONFIGURASI GLOBAL
=================================
Berisi konstanta warna, resolusi, FPS, tetapan gameplay,
dan pengaturan default untuk game "SNAKE & MEAT HUNTER".
"""

# -----------------------------------------------------------------------------
# RESOLUSI & LAYAR
# -----------------------------------------------------------------------------
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Header bar (area informasi di atas board)
HEADER_HEIGHT = 60

# Board (area bermain)
BOARD_WIDTH = SCREEN_WIDTH
BOARD_HEIGHT = SCREEN_HEIGHT - HEADER_HEIGHT   # 540

# Ukuran sel grid dan jumlah kolom/baris
CELL_SIZE = 20
GRID_COLS = BOARD_WIDTH // CELL_SIZE        # 40 kolom
GRID_ROWS = BOARD_HEIGHT // CELL_SIZE       # 27 baris

# ---------------------------------------------------------------------------
# FPS & KECEPATAN DASAR
# ---------------------------------------------------------------------------
FPS = 60
BASE_SPEED = 6.5            # Langkah per detik (awal)
SPEED_INCREMENT = 0.35       # Tambahan kecepatan per interval skor
DIFFICULTY_INTERVAL = 20      # Skor berapa kecepatan bertambah
MAX_SPEED = 18.0                # Kecepatan maksimum

# ---------------------------------------------------------------------------
# WARNA (RGB)
# ---------------------------------------------------------------------------
COLOR_BG        = (18, 25, 35)
COLOR_GRID      = (28, 38, 52)
COLOR_BG_HEADER = (10, 14, 20)
COLOR_BORDER_HDR  = (60, 75, 95)

WARNA_ULAR_KEPALA = (40, 180, 70)
WARNA_ULAR_BADAN = (55, 205, 90)
WARNA_MATA    = (255, 255, 255)
WARNA_PUPIL   = (20, 20, 20)
WARNA_LIDAH    = (255, 60, 60)

WARNA_DAGING        = (220, 45, 45)
WARNA_DAGING_SHADOW = (20, 20, 20)
WARNA_DAGING_HL    = (255, 255, 180)
WARNA_DAGING_GLOW   = (255, 200, 40)
WARNA_DAGING_SUPER  = (255, 215, 0)
WARNA_DAGING_BAYANG = (180, 130, 0)

WARNA_TEKS_WHITE  = (230, 235, 240)
WARNA_TEKS_KUNING = (255, 230, 120)
WARNA_TEKS_MERAH   = (255, 100, 100)
WARNA_TEKS_HIJAU = (120, 230, 140)

# ---------------------------------------------------------------------------
# ARAH
# ---------------------------------------------------------------------------
DIR_ATAS    = (0, -1)
DIR_BAWAH   = (0, 1)
DIR_KIRI    = (-1, 0)
DIR_KANAN   = (1, 0)

# ---------------------------------------------------------------------------
# STATE MACHINE
# ---------------------------------------------------------------------------
STATE_MENU     = "menu"
STATE_PLAYING  = "playing"
STATE_PAUSED   = "paused"
STATE_GAMEOVER = "gameover"

# ---------------------------------------------------------------------------
# MAKANAN
# ---------------------------------------------------------------------------
POIN_DAGING_DASAR = 10
POIN_SUPERFOOD  = 30
SUPERFOOD_LIFETIME = 7.0           # detik
SUPERFOOD_TRIGGER_SCORE = 100    # Muncul tiap kelipatan skor ini
MAX_SUPERFOOD_ALIVE = 1            # Maks superfood aktif di board

# ---------------------------------------------------------------------------
# LEVEL & RINTANGAN
# ---------------------------------------------------------------------------
LEVEL_SCORE_THRESHOLDS = [0, 300, 800]   # Skor untuk masuk Level 1, 2, 3
MODE_CLASSIC = "classic"
MODE_HUNTER  = "hunter"

# ---------------------------------------------------------------------------
# POWER-UP DURASI
# ---------------------------------------------------------------------------
DURASI_SPEED_BOOST  = 5.0   # detik
DURASI_SHIELD       = 6.0   # detik
DURASI_MEAT_MAGNET  = 7.0   # detik
SPEED_BOOST_MULTIPLIER = 1.5
MAGNET_RADIUS_CELLS = 6
