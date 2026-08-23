"""
MODUL SISTEM HIGH SCORE
=================================
Penyimpanan skor tertinggi, nama pemain, dan statistik game
ke file JSON (`highscore.json`) secara persisten dan aman.
"""

import json
import os
import time

HIGHSCORE_FILE = "highscore.json"
MAX_ENTRIES = 10  # Maksimal entri di leaderboard

DEFAULT_DATA = {
    "entries": [],          # list dict: {name, score, level, date}
    "total_games": 0,
    "total_meat_eaten": 0,
    "best_score": 0,
}


class HighScoreSystem:
    """Mengelola high score lokal berbasis file JSON."""

    def __init__(self, filename=HIGHSCORE_FILE):
        self.filename = filename
        self.data = self._load()

    # ------------------------------------------------------------------
    def _load(self):
        """Muat data dari file JSON. Kembalikan default jika rusak/tidak ada."""
        if not os.path.exists(self.filename):
            return dict(DEFAULT_DATA)
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            # Pastikan struktur lengkap
            for key, val in DEFAULT_DATA.items():
                if key not in loaded:
                    loaded[key] = val
            return loaded
        except (json.JSONDecodeError, OSError, TypeError):
            return dict(DEFAULT_DATA)

    # ------------------------------------------------------------------
    def _save(self):
        """Simpan data ke file JSON secara atomik & aman."""
        try:
            tmp_file = self.filename + ".tmp"
            with open(tmp_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            os.replace(tmp_file, self.filename)
        except OSError:
            pass  # Abaikan kegagalan menulis; game tetap berjalan

    # ------------------------------------------------------------------
    def get_best_score(self):
        """Kembalikan skor terbaik keseluruhan."""
        return self.data.get("best_score", 0)

    # ------------------------------------------------------------------
    def add_entry(self, name, score, level):
        """
        Tambahkan entri skor baru ke leaderboard.
        Simpan otomatis jika skor masuk top 10 atau merupakan best score.
        """
        entry = {
            "name": name.strip() or "PLAYER",
            "score": score,
            "level": level,
            "date": time.strftime("%Y-%m-%d %H:%M"),
        }
        self.data["entries"].append(entry)

        # Urutkan descending berdasarkan skor, ambil 10 teratas
        self.data["entries"].sort(key=lambda e: e["score"], reverse=True)
        self.data["entries"] = self.data["entries"][:MAX_ENTRIES]

        self.data["total_games"] += 1

        if score > self.data["best_score"]:
            self.data["best_score"] = score

        self._save()

    # ------------------------------------------------------------------
    def update_stats(self, meat_eaten):
        """Perbarui statistik kumulatif."""
        self.data["total_meat_eaten"] += meat_eaten
        self._save()

    # ------------------------------------------------------------------
    def get_entries(self):
        """Kembalikan daftar entri leaderboard (list dict)."""
        return self.data.get("entries", [])

    # ------------------------------------------------------------------
    def reset_all(self):
        """Reset seluruh data (opsional)."""
        self.data = dict(DEFAULT_DATA)
        self._save()