#!/usr/bin/env python3
"""Entry point executable for Pindah Badak! educational game."""

from src.gameplay.game_engine import GameEngine


def main():
    engine = GameEngine()
    engine.run()


if __name__ == "__main__":
    main()
