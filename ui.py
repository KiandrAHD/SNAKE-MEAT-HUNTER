"""
MODUL UI (HUD, MENU, PAUSE, GAME OVER, LEADERBOARD)
====================================================
Menangani rendering antarmuka pemain: header HUD, menu utama,
pause menu, game over, dan leaderboard/high score table.
"""

import pygame

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, HEADER_HEIGHT, BOARD_HEIGHT,
    COLOR_BG, COLOR_GRID, COLOR_BG_HEADER, COLOR_BORDER_HDR,
    WARNA_TEKS_WHITE, WARNA_TEKS_KUNING, WARNA_TEKS_MERAH, WARNA_TEKS_HIJAU,
    WARNA_DAGING_SUPER,
)


class UI:
    """Kelas antarmuka utama yang merender semua elemen UI."""

    def __init__(self, glow_font=None, font=None, small_font=None, big_font=None, huge_font=None):
        self.glow_font = glow_font
        self.font = font
        self.small_font = small_font
        self.big_font = big_font
        self.huge_font = huge_font

    # ------------------------------------------------------------------
    # HEADER / HUD
    # ------------------------------------------------------------------
    def draw_hud(self, surface, score, high_score, level, mode_name,
                 active_powerups=None, muted=False):
        """Gambar header bar & HUD dalam permainan."""
        header_rect = pygame.Rect(0, 0, SCREEN_WIDTH, HEADER_HEIGHT)
        pygame.draw.rect(surface, COLOR_BG_HEADER, header_rect)
        pygame.draw.line(surface, COLOR_BORDER_HDR, (0, HEADER_HEIGHT - 1),
                         (SCREEN_WIDTH, HEADER_HEIGHT - 1), 2)

        font = self.small_font if self.small_font else self.font

        # Judul game di kiri
        title = font.render("SNAKE & MEAT HUNTER", True, WARNA_TEKS_HIJAU)
        surface.blit(title, (15, 6))

        # Mode & level di bawah judul
        mode_and_level = font.render(f"{mode_name}  •  LV{level}", True, WARNA_TEKS_KUNING)
        surface.blit(mode_and_level, (15, 32))

        # Skor di tengah
        score_text = font.render(f"SCORE: {score}", True, WARNA_TEKS_WHITE)
        surface.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 8))

        high_text = font.render(f"BEST: {high_score}", True, WARNA_TEKS_KUNING)
        surface.blit(high_text, (SCREEN_WIDTH // 2 - high_text.get_width() // 2, 30))

        # Info kanan
        hints = "P: Pause   M: Mute" + (" (OFF)" if muted else "")
        hint_text = font.render(hints, True, WARNA_TEKS_WHITE)
        surface.blit(hint_text, (SCREEN_WIDTH - hint_text.get_width() - 15, 8))

        # Indicator power-up aktif di header (bar kecil)
        if active_powerups:
            x_start = SCREEN_WIDTH - 15
            for kind, remaining in reversed(list(active_powerups.items())):
                color = {
                    'speed': (255, 220, 60),
                    'shield': (90, 180, 255),
                    'magnet': (255, 120, 200),
                }.get(kind, WARNA_TEKS_WHITE)
                bar_w = 6
                bar_h = 30
                bar_x = x_start - bar_w
                bar_y = HEADER_HEIGHT - bar_h - 4
                # Posisi progress
                remain = max(0.0, min(1.0, remaining / {
                    'speed': 5.0, 'shield': 6.0, 'magnet': 7.0}.get(kind, 1.0)))
                pygame.draw.rect(surface, (60, 60, 60),
                                 (bar_x, bar_y, bar_w, bar_h), border_radius=3)
                fill_h = int(bar_h * remain)
                pygame.draw.rect(surface, color,
                                 (bar_x, bar_y + bar_h - fill_h, bar_w, fill_h),
                                 border_radius=3)
                x_start -= bar_w + 3

    # ------------------------------------------------------------------
    # MENU UTAMA
    # ------------------------------------------------------------------
    def draw_main_menu(self, surface, menu_entries, selected_index, high_score,
                       muted=False, idx=None):
        """Render menu utama dengan entri menu & leaderboard ringkas."""
        overlay = pygame.Surface((SCREEN_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        surface.blit(overlay, (0, HEADER_HEIGHT))

        center_x = SCREEN_WIDTH // 2
        center_y = HEADER_HEIGHT + BOARD_HEIGHT // 2

        big_font = self.big_font if self.big_font else self.font
        title = big_font.render("SNAKE & MEAT HUNTER", True, WARNA_TEKS_HIJAU)
        surface.blit(title, (center_x - title.get_width() // 2, center_y - 130))

        desc = self.font.render("Berburu daging, hindari racun & rintangan!", True, WARNA_TEKS_WHITE)
        surface.blit(desc, (center_x - desc.get_width() // 2, center_y - 90))

        if high_score > 0:
            best = self.font.render(f"BEST SCORE: {high_score}", True, WARNA_TEKS_KUNING)
            surface.blit(best, (center_x - best.get_width() // 2, center_y - 60))

        # Menu items
        for i, entry in enumerate(menu_entries):
            color = WARNA_TEKS_HIJAU if i == selected_index else WARNA_TEKS_WHITE
            prefix = ">>> " if i == selected_index else "    "
            text_surf = self.font.render(f"{prefix}{entry}", True, color)
            surface.blit(text_surf, (center_x - text_surf.get_width() // 2,
                                     center_y - 20 + i * 30))

        # Kontrol footer
        footer = self.small_font.render("Arahkan: UP/DOWN  •  OK: ENTER  •  Mute: M", True, WARNA_TEKS_KUNING)
        surface.blit(footer, (center_x - footer.get_width() // 2, center_y + 130))

    # ------------------------------------------------------------------
    # MENU PAUSE
    # ------------------------------------------------------------------
    def draw_pause(self, surface, pause_entries, selected_index):
        """Render pause menu dengan opsi Resume/Restart/Menu."""
        overlay = pygame.Surface((SCREEN_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, HEADER_HEIGHT))

        center_x = SCREEN_WIDTH // 2
        center_y = HEADER_HEIGHT + BOARD_HEIGHT // 2

        big_font = self.big_font if self.big_font else self.font
        title = big_font.render("PAUSED", True, WARNA_TEKS_MERAH)
        surface.blit(title, (center_x - title.get_width() // 2, center_y - 60))

        for i, entry in enumerate(pause_entries):
            color = WARNA_TEKS_HIJAU if i == selected_index else WARNA_TEKS_WHITE
            prefix = ">>> " if i == selected_index else "    "
            text_surf = self.font.render(f"{prefix}{entry}", True, color)
            surface.blit(text_surf, (center_x - text_surf.get_width() // 2,
                                     center_y - 20 + i * 30))

    # ------------------------------------------------------------------
    # GAME OVER
    # ------------------------------------------------------------------
    def draw_game_over(self, surface, score, high_score, level, entries_count, name_await):
        """Render layar game over + form input nama (jika rekor baru)."""
        overlay = pygame.Surface((SCREEN_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        surface.blit(overlay, (0, HEADER_HEIGHT))

        center_x = SCREEN_WIDTH // 2
        center_y = HEADER_HEIGHT + BOARD_HEIGHT // 2

        big_font = self.big_font if self.big_font else self.font
        title = big_font.render("GAME OVER", True, WARNA_TEKS_MERAH)
        surface.blit(title, (center_x - title.get_width() // 2, center_y - 100))

        score_text = self.font.render(f"Skor Akhir: {score}", True, WARNA_TEKS_WHITE)
        surface.blit(score_text, (center_x - score_text.get_width() // 2, center_y - 40))

        best_text = self.font.render(f"Best Score: {high_score}", True, WARNA_TEKS_KUNING)
        surface.blit(best_text, (center_x - best_text.get_width() // 2, center_y - 5))

        if name_await:
            prompt = self.font.render("Masukkan nama: " + name_await + "_", True, WARNA_TEKS_HIJAU)
            surface.blit(prompt, (center_x - prompt.get_width() // 2, center_y + 40))
            info = self.small_font.render("Tekan ENTER untuk simpan  •  ESC untuk skip", True, WARNA_TEKS_KUNING)
            surface.blit(info, (center_x - info.get_width() // 2, center_y + 75))
        else:
            restart = self.font.render("Tekan R / ENTER untuk Restart  •  ESC: Menu", True, WARNA_TEKS_HIJAU)
            surface.blit(restart, (center_x - restart.get_width() // 2, center_y + 60))

        # Level info
        level_text = self.small_font.render(f"Selesai di Level {level}", True, WARNA_TEKS_WHITE)
        surface.blit(level_text, (center_x - level_text.get_width() // 2, center_y + 110))

    # ------------------------------------------------------------------
    # LEADERBOARD
    # ------------------------------------------------------------------
    def draw_leaderboard(self, surface, entries, title="LEADERBOARD"):
        """Render tabel skor tertinggi (leaderboard) dari daftar entri."""
        overlay = pygame.Surface((SCREEN_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 230))
        surface.blit(overlay, (0, HEADER_HEIGHT))

        center_x = SCREEN_WIDTH // 2
        top_y = HEADER_HEIGHT + 30

        big_font = self.big_font if self.big_font else self.font
        title_surf = big_font.render(title, True, WARNA_TEKS_KUNING)
        surface.blit(title_surf, (center_x - title_surf.get_width() // 2, top_y))
        top_y += 50

        if not entries:
            empty = self.font.render("Belum ada skor. Jadilah yang pertama!", True, WARNA_TEKS_WHITE)
            surface.blit(empty, (center_x - empty.get_width() // 2, top_y + 20))
        else:
            # Header kolom
            header = self.small_font.render(
                f"{'#':<4}{'NAMA':<15}{'SKOR':>8}{'LV':>5}  {'TANGGAL':<12}",
                True, WARNA_TEKS_HIJAU)
            surface.blit(header, (center_x - header.get_width() // 2, top_y))
            top_y += 25

            for i, entry in enumerate(entries[:10]):
                line = (f"{i+1:<4}{entry['name'][:12]:<15}{entry['score']:>8}"
                        f"{entry.get('level', 1):>5}  {entry.get('date', '')[:10]:<12}")
                color = WARNA_TEKS_KUNING if i == 0 else WARNA_TEKS_WHITE
                row = self.small_font.render(line, True, color)
                surface.blit(row, (center_x - row.get_width() // 2, top_y))
                top_y += 22

        footer = self.small_font.render("ESC / ENTER: Kembali ke Menu", True, WARNA_TEKS_KUNING)
        surface.blit(footer, (center_x - footer.get_width() // 2, SCREEN_HEIGHT - 30))