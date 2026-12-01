"""
main.py - Ultimate Speed Racing Entry Point
Launches the 2D Racing Game built with Python and Pygame.
"""

import sys
import os

# Ensure project root is in system path for reliable execution in VS Code or CLI
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.game import Game


def main():
    """Initializes and runs the Ultimate Speed Racing game."""
    try:
        game = Game()
        game.run()
    except KeyboardInterrupt:
        print("\n[Game] Exiting on user interrupt. Thank you for playing!")
        sys.exit(0)
    except Exception as e:
        print(f"\n[Game Error] An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
