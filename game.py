"""
MODUL MANAJER GAME (INTI)
=================================
Mengelola state machine (Menu, Playing, Paused, GameOver), event handler,
game loop, inisialisasi, update logika, dan rendering semua elemen.
"""

import pygame

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, HEADER_HEIGHT, BOARD_HEIGHT,
    GRID_COLS, GRID_ROWS, COLOR_BG,
    STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAMEOVER,
    MODE_CLASSIC, MODE_HUNTER,
    DURASI_SPEED_BOOST, DURASI_SHIELD, DURASI_MEAT_MAGNET,
    SPEED_BOOST_MULTIPLIER,
)

from snake import Snake, Direction
from food import FoodManager, PowerUp
from obstacle import ObstacleManager, Obstacle
from ui import UI
from highscore import HighScoreSystem
from effects import EffectManager
from sound import AudioManager


class Game:
    """Kelas utama: mengelola seluruh siklus hidup game."""

    def __init__(self):
        pygame.init()

        # Window
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("SNAKE & MEAT HUNTER - Python Edition")
        self.clock = pygame.time.Clock()
        self.running = True

        # Font
        self._init_fonts()

        # State & menu
        self.state = STATE_MENU
        self.sub_menu = "main"  # main / leaderboard / mode_select
        self.menu_index = 0
        self.pause_index = 0

        # UI
        self.ui = UI(self.font_big, self.font, self.font_small, self.font_big, self.font_huge)

        # Audio
        self.audio = AudioManager()

        # High score
        self.highscore = HighScoreSystem()

        # Mode default
        self.current_mode = MODE_CLASSIC

        # Objek game
        start_col = GRID_COLS // 2
        start_row = GRID_ROWS // 2
        self.snake = Snake(start_col, start_row)
        self.food_mgr = FoodManager(self.snake)
        self.obstacle_mgr = ObstacleManager(self.snake, self.food_mgr, self.current_mode)
        self.effects = EffectManager(self.highscore)

        # Variable gameplay
        self.score = 0
        self.speed = 6.5
        self.move_timer = 0.0
        self.elapsed = 0.0            # total waktu bermain (detik)
        self.meat_eaten = 0

        # Game over
        self.gameover_score = 0
        self.name_entry = None
        self.name_buffer = ""
        self.final_level = 1

        self._reset_game_objects()

    # ------------------------------------------------------------------
    def _init_fonts(self):
        try:
            self.font_small = pygame.font.SysFont("consolas", 16)
            self.font = pygame.font.SysFont("consolas", 22)
            self.font_big = pygame.font.SysFont("consolas", 36)
            self.font_huge = pygame.font.SysFont("consolas", 56)
        except Exception:
            self.font_small = pygame.font.Font(None, 18)
            self.font = pygame.font.Font(None, 24)
            self.font_big = pygame.font.Font(None, 40)
            self.font_huge = pygame.font.Font(None, 60)

    # ------------------------------------------------------------------
    def _reset_game_objects(self):
        start_col = GRID_COLS // 2
        start_row = GRID_ROWS // 2
        self.snake.reset(start_col, start_row)
        self.food_mgr = FoodManager(self.snake)
        self.obstacle_mgr = ObstacleManager(self.snake, self.food_mgr, self.current_mode)
        self.obstacle_mgr.reset()
        self.effects.reset()

        self.score = 0
        self.speed = 6.5
        self.move_timer = 0.0
        self.elapsed = 0.0
        self.meat_eaten = 0
        self.gameover_score = 0

        # Spawn awal
        self.food_mgr.spawn_meat(2)
        self.food_mgr.ensure_meat_available(2)

    # ------------------------------------------------------------------
    # GAME LOOP
    # ------------------------------------------------------------------
    def run(self):
        """Loop utama game."""
        self.audio.start_bgm()
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)

            self._handle_events()

            if self.state == STATE_PLAYING:
                self._update(dt)

            # Efek selalu diupdate (agar shake & float text berjalan di semua state)
            self.effects.update(dt if self.state == STATE_PLAYING else 0.0)

            self._render()
            pygame.display.flip()

        self._quit_cleanly()

    # ------------------------------------------------------------------
    # EVENT HANDLING
    # ------------------------------------------------------------------
    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            if event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)

    def _handle_keydown(self, key):
        """Proses input keyboard berdasarkan state."""
        # === MENU UTAMA ===
        if self.state == STATE_MENU:
            self._menu_keydown(key)
            return

        # === PAUSE MENU ===
        if self.state == STATE_PAUSED:
            self._pause_keydown(key)
            return

        # === GAME OVER (input nama) ===
        if self.state == STATE_GAMEOVER:
            self._gameover_keydown(key)
            return

        # === PLAYING ===
        if self.state == STATE_PLAYING:
            self._playing_keydown(key)

    # ------------------------------------------------------------------
    def _menu_keydown(self, key):
        if self.sub_menu == "main":
            entries = ["Start Game", "Select Mode", "Leaderboard", "Settings / Controls", "Exit"]
            if key == pygame.K_UP or key == pygame.K_w:
                self.menu_index = (self.menu_index - 1) % len(entries)
            elif key == pygame.K_DOWN or key == pygame.K_s:
                self.menu_index = (self.menu_index + 1) % len(entries)
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                sel = self.menu_index
                if sel == 0:
                    self._start_new_game()
                elif sel == 1:
                    self.sub_menu = "mode_select"
                    self.menu_index = 0
                elif sel == 2:
                    self.sub_menu = "leaderboard"
                elif sel == 3:
                    self.sub_menu = "settings"
                elif sel == 4:
                    self.running = False
            elif key == pygame.K_ESCAPE:
                self.running = False
        elif self.sub_menu == "mode_select":
            modes = ["Classic Mode", "Hunter Survival Mode"]
            if key == pygame.K_UP or key == pygame.K_w:
                self.menu_index = (self.menu_index - 1) % len(modes)
            elif key == pygame.K_DOWN or key == pygame.K_s:
                self.menu_index = (self.menu_index + 1) % len(modes)
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.current_mode = MODE_CLASSIC if self.menu_index == 0 else MODE_HUNTER
                self.sub_menu = "main"
                self.menu_index = 0
            elif key == pygame.K_ESCAPE:
                self.sub_menu = "main"
                self.menu_index = 0
        elif self.sub_menu == "leaderboard":
            if key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.sub_menu = "main"
                self.menu_index = 0
        elif self.sub_menu == "settings":
            if key == pygame.K_ESCAPE or key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.sub_menu = "main"
                self.menu_index = 0
            elif key == pygame.K_m:
                self.audio.toggle_mute()

    # ------------------------------------------------------------------
    def _pause_keydown(self, key):
        entries = ["Resume", "Restart", "Main Menu", "Exit"]
        if key == pygame.K_UP or key == pygame.K_w:
            self.pause_index = (self.pause_index - 1) % len(entries)
        elif key == pygame.K_DOWN or key == pygame.K_s:
            self.pause_index = (self.pause_index + 1) % len(entries)
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            sel = self.pause_index
            if sel == 0:
                self.state = STATE_PLAYING
            elif sel == 1:
                self._start_new_game()
            elif sel == 2:
                self.state = STATE_MENU
                self.sub_menu = "main"
                self.menu_index = 0
            elif sel == 3:
                self.running = False
        elif key == pygame.K_p:
            self.state = STATE_PLAYING
        elif key == pygame.K_ESCAPE:
            self.state = STATE_PLAYING

    # ------------------------------------------------------------------
    def _gameover_keydown(self, key):
        if self.name_entry is not None:
            # Input nama
            if key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
                name = self.name_buffer.strip() or "PLAYER"
                self.highscore.add_entry(name, self.gameover_score, self.final_level)
                self.highscore.update_stats(self.meat_eaten)
                self.name_entry = None
                self.name_buffer = ""
            elif key == pygame.K_ESCAPE:
                self.name_entry = None
                self.name_buffer = ""
            elif key == pygame.K_BACKSPACE:
                self.name_buffer = self.name_buffer[:-1]
            elif len(self.name_buffer) < 12 and 32 <= key <= 126:
                self.name_buffer += chr(key)
            return

        # Layar game over tanpa input nama
        if key in (pygame.K_r, pygame.K_RETURN, pygame.K_KP_ENTER):
            self._start_new_game()
        elif key == pygame.K_ESCAPE:
            self.state = STATE_MENU
            self.sub_menu = "main"
            self.menu_index = 0

    # ------------------------------------------------------------------
    def _playing_keydown(self, key):
        direction = Direction.from_key(key)
        if direction is not None:
            self.snake.change_direction(direction)
            return
        if key == pygame.K_p:
            self.state = STATE_PAUSED
            self.pause_index = 0
        elif key == pygame.K_ESCAPE:
            self.state = STATE_PAUSED
            self.pause_index = 0
        elif key == pygame.K_m:
            self.audio.toggle_mute()

    # ------------------------------------------------------------------
    def _start_new_game(self):
        """Mulai permainan baru."""
        self.current_mode = self.current_mode
        self._reset_game_objects()
        self.obstacle_mgr = ObstacleManager(self.snake, self.food_mgr, self.current_mode)
        self.obstacle_mgr.reset()
        self.state = STATE_PLAYING

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------
    def _update(self, dt):
        self.elapsed += dt

        # Update power-up timer
        self.snake.update_powerups(dt)

        # Update makanan (spawn golden, power-up)
        self.food_mgr.update(dt, self.score, self.elapsed)

        # Update rintangan & level
        self.obstacle_mgr.update(dt, self.score)

        # Magnet aktif: tarik daging
        if self.snake.magnet_active:
            self.food_mgr.apply_magnet(self.snake.head)

        # Pergerakan
        move_interval = 1.0 / self._current_speed()
        self.move_timer += dt

        max_steps = 3
        steps = 0
        while self.move_timer >= move_interval and steps < max_steps:
            self.move_timer -= move_interval
            self._step()
            steps += 1
            if not self.snake.alive:
                break

    def _current_speed(self):
        """Kecepatan saat ini (termasuk speed boost)."""
        base = self.speed
        return base * self.snake.get_current_speed_multiplier()

    def _step(self):
        """Satu langkah logika gerakan."""
        self.snake.update()

        # Kolisi dinding
        if self.snake.check_wall_collision():
            self._trigger_game_over()
            return

        # Kolisi rintangan
        if not self.snake.shield_active and self.obstacle_mgr.check_collision(self.snake.head):
            self.snake.alive = False
            self._trigger_game_over("obstacle")
            return

        # Kolisi tubuh sendiri
        if self.snake.check_self_collision():
            self._trigger_game_over()
            return

        # --- Makan daging ---
        points, kind, pos = self.food_mgr.check_eat_meat(self.snake.head)
        if kind is not None:
            cell_px = pos[0] * 20 + 10
            cell_py = HEADER_HEIGHT + pos[1] * 20 + 10

            if kind == 'raw':
                self.score += 100
                self.snake.queue_growth(1)
                self.audio.play_sfx('eat')
                self.effects.add_floating_text(cell_px, cell_py, "+100", (255, 255, 255))
                self.effects.spawn_burst(cell_px, cell_py, (220, 45, 45))
            elif kind == 'golden':
                self.score += 300
                self.snake.queue_growth(2)
                self.audio.play_sfx('golden')
                self.effects.add_floating_text(cell_px, cell_py, "+300 GOLDEN!", (255, 215, 0))
                self.effects.spawn_burst(cell_px, cell_py, (255, 215, 0), count=18)
            elif kind == 'poison':
                self.snake.cut_tail(1)
                self.audio.play_sfx('poison')
                self.effects.add_floating_text(cell_px, cell_py, "-1 SEGMEN!", (180, 60, 255))
                self.effects.spawn_burst(cell_px, cell_py, (150, 60, 190), count=10)
                # Disorientasi singkat: tambah kecepatan 2 detik (tanpa skill)
                self.snake.activate_speed(2.0)  # speed boost singkat sebagai efek racun

            self.meat_eaten += 1
            self.food_mgr.ensure_meat_available(2)

            # Update kecepatan sesuai skor
            self._update_speed_level()

        # --- Makan power-up ---
        powerup_kind = self.food_mgr.check_eat_powerup(self.snake.head)
        if powerup_kind:
            self.audio.play_sfx('powerup')
            if powerup_kind == PowerUp.TYPE_SPEED:
                self.snake.activate_speed(DURASI_SPEED_BOOST)
                self.effects.add_floating_text(
                    self.snake.head[0] * 20 + 10,
                    HEADER_HEIGHT + self.snake.head[1] * 20 + 10,
                    "SPEED UP!", (255, 220, 60))
            elif powerup_kind == PowerUp.TYPE_SHIELD:
                self.snake.activate_shield(DURASI_SHIELD)
                self.effects.add_floating_text(
                    self.snake.head[0] * 20 + 10,
                    HEADER_HEIGHT + self.snake.head[1] * 20 + 10,
                    "SHIELD!", (90, 180, 255))
            elif powerup_kind == PowerUp.TYPE_MAGNET:
                self.snake.activate_magnet(DURASI_MEAT_MAGNET)
                self.effects.add_floating_text(
                    self.snake.head[0] * 20 + 10,
                    HEADER_HEIGHT + self.snake.head[1] * 20 + 10,
                    "MEAT MAGNET!", (255, 120, 200))

    def _update_speed_level(self):
        """Update kecepatan dasar berdasarkan skor (dynamic difficulty)."""
        increments = self.score // 100
        new_speed = 6.5 + increments * 0.35
        self.speed = min(new_speed, 18.0)

    # ------------------------------------------------------------------
    def _trigger_game_over(self, reason="wall"):
        """Transisi ke game over, simpan skor & tampilkan form nama."""
        pygame.mixer.Channel(7).play(self.audio.sfx.get('gameover', None)) if self.audio.sfx.get('gameover') else None
        self.audio.stop()
        self.audio.set_muted(False)

        self.gameover_score = self.score
        self.final_level = self.obstacle_mgr.get_level(self.score)

        # Jika skor masuk top 10 / rekor baru → minta nama
        entries = self.highscore.get_entries()
        is_best = self.score > self.highscore.get_best_score()
        is_top10 = len(entries) < 10 or (entries and self.score > entries[-1].get('score', 0))
        if is_best or is_top10:
            self.name_entry = True
            self.name_buffer = ""
        else:
            # Simpan langsung tanpa nama bila tidak masuk leaderboard (paling bawah)
            pass

        self.effects.trigger_shake(0.5, 8.0)
        self.state = STATE_GAMEOVER

    # ------------------------------------------------------------------
    # RENDER
    # ------------------------------------------------------------------
    def _render(self):
        offset_x, offset_y = self.effects.get_shake_offset()

        # Layar didasarkan pada offset shake
        self.screen.fill(COLOR_BG)
        self._draw_board_background(offset_x, offset_y)

        if self.state in (STATE_PLAYING, STATE_PAUSED):
            self.food_mgr.draw(self.screen)
            self.obstacle_mgr.draw(self.screen)
            self.snake.draw(self.screen)
            self.effects.draw(self.screen, self.font)

        # UI overlay
        if self.state == STATE_MENU:
            if self.sub_menu == "leaderboard":
                self.ui.draw_leaderboard(self.screen, self.highscore.get_entries())
            elif self.sub_menu == "mode_select":
                self._draw_mode_select()
            elif self.sub_menu == "settings":
                self._draw_settings()
            else:
                entries = ["Start Game", "Select Mode", "Leaderboard", "Settings / Controls", "Exit"]
                self.ui.draw_main_menu(self.screen, entries, self.menu_index,
                                       self.highscore.get_best_score(),
                                       self.audio.muted)
        elif self.state == STATE_PAUSED:
            entries = ["Resume", "Restart", "Main Menu", "Exit"]
            self.ui.draw_pause(self.screen, entries, self.pause_index)
        elif self.state == STATE_GAMEOVER:
            name_await = self.name_buffer if self.name_entry else ""
            self.ui.draw_game_over(self.screen, self.gameover_score,
                                   self.highscore.get_best_score(),
                                   self.final_level,
                                   len(self.highscore.get_entries()),
                                   name_await)

        # HUD (header) selalu
        mode_name = "Classic" if self.current_mode == MODE_CLASSIC else "Hunter"
        self.ui.draw_hud(self.screen, self.score, self.highscore.get_best_score(),
                         self.obstacle_mgr.get_level(self.score), mode_name,
                         self.snake.get_active_powerups(), self.audio.muted)

    def _draw_mode_select(self):
        overlay = pygame.Surface((SCREEN_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 230))
        self.screen.blit(overlay, (0, HEADER_HEIGHT))

        cx, cy = SCREEN_WIDTH // 2, HEADER_HEIGHT + BOARD_HEIGHT // 2
        title = self.font_big.render("SELECT GAME MODE", True, (255, 230, 120))
        self.screen.blit(title, (cx - title.get_width() // 2, cy - 100))

        modes = ["Classic Mode", "Hunter Survival Mode"]
        for i, m in enumerate(modes):
            color = (120, 230, 140) if i == self.menu_index else (230, 235, 240)
            text = f">>> {m}" if i == self.menu_index else f"    {m}"
            surf = self.font.render(text, True, color)
            self.screen.blit(surf, (cx - surf.get_width() // 2, cy - 20 + i * 30))

        desc = self.small_font.render("Classic: tanpa rintangan. Hunter: rintangan dinamis + power-up aktif",
                                      True, (255, 230, 120))
        self.screen.blit(desc, (cx - desc.get_width() // 2, cy + 50))

    def _draw_settings(self):
        overlay = pygame.Surface((SCREEN_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 230))
        self.screen.blit(overlay, (0, HEADER_HEIGHT))

        cx, cy = SCREEN_WIDTH // 2, HEADER_HEIGHT + BOARD_HEIGHT // 2
        title = self.font_big.render("SETTINGS / CONTROLS", True, (255, 230, 120))
        self.screen.blit(title, (cx - title.get_width() // 2, cy - 110))

        mute_status = "MUTED" if self.audio.muted else "ON"
        lines = [
            f"AUDIO: {mute_status}  (Tekan M untuk toggle)",
            "GERAK: Panah / WASD",
            "PAUSE: P / ESC",
            "MENU: Arrow UP/DOWN + ENTER",
            "MUTE: M",
            "",
            "ESC: Kembali ke Menu",
        ]
        for i, line in enumerate(lines):
            color = (230, 235, 240) if not line.startswith("AUDIO") else (
                (255, 100, 100) if self.audio.muted else (120, 230, 140))
            surf = self.font.render(line, True, color)
            self.screen.blit(surf, (cx - surf.get_width() // 2, cy - 50 + i * 30))

    # ------------------------------------------------------------------
    def _draw_board_background(self, offset_x=0, offset_y=0):
        """Gambar latar board dengan grid, dikombinasikan offsets shake."""
        self.screen.fill(COLOR_BG)

        # Grid
        for col in range(GRID_COLS + 1):
            x = col * 20 + offset_x
            pygame.draw.line(self.screen, (28, 38, 52),
                             (x, HEADER_HEIGHT + offset_y),
                             (x, SCREEN_HEIGHT + offset_y), 1)
        for row in range(GRID_ROWS + 1):
            y = HEADER_HEIGHT + row * 20 + offset_y
            pygame.draw.line(self.screen, (28, 38, 52),
                             (0 + offset_x, y),
                             (SCREEN_WIDTH + offset_x, y), 1)

        # Border
        pygame.draw.rect(self.screen, (60, 75, 95),
                         (offset_x, HEADER_HEIGHT + offset_y,
                          SCREEN_WIDTH, BOARD_HEIGHT), 2)

    # ------------------------------------------------------------------
    def _quit_cleanly(self):
        self.audio.shutdown()
        pygame.quit()