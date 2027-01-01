import logging
import sys

import pygame

from src.engine.game import Game


def main() -> None:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    try:
        Game().run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    sys.exit(main())
