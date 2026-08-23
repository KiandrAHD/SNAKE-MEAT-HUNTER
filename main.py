"""
MODUL UTAMA (ENTRY POINT)
=================================
Memulai game: membuat instance Game (yang menginisialisasi Pygame sendiri)
dan menjalankan game loop-nya.
"""

import sys

from game import Game


def main():
    """Fungsi utama program."""
    game = Game()
    game.run()
    sys.exit(0)


if __name__ == "__main__":
    main()