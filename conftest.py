import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest


@pytest.fixture(autouse=True)
def initialize_pygame():
    from config import init_pygame

    init_pygame()
    yield
    pygame.quit()
