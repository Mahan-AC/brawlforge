import os
from pathlib import Path

import pygame

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "src" / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
SOUNDS_DIR = ASSETS_DIR / "sounds"
MAPS_DIR = IMAGES_DIR / "MAPS"

API_KEY = os.getenv("METIS_API_KEY")
API_BASE_URL = os.getenv(
    "METIS_API_BASE_URL", "https://api.metisai.ir/openai/v1"
)
AI_MODEL = os.getenv("METIS_MODEL", "gpt-4o-mini")
AI_TIMEOUT_SECONDS = 8  # a slow API must never keep the boss silent for minutes

WINDOW_WIDTH = 1250
WINDOW_HEIGHT = 700
FPS = 60
CAPTION = "Brawlforge"
TILE_SIZE = 40
TILE_TYPES = 21
TILE_TYPES_2 = 64
TILE_TYPES_3 = 64
TILE_TYPES_4 = 54
TILE_TYPES_5 = 72
TILE_TYPES_6 = 53
TILE_TYPES_7 = 63
tile_images = []

# TODO(review): Keep displayed and gameplay stats separate until the mismatch is approved.
CHARACTERS = (
    {
        "id": 1,
        "ability": "wizard",
        "display_name": "Wizard",
        "image_key": "char_1_img",
        "image_position": (425, 110),
        "stats_position": (210, 150),
        "display_stats": {"hp": 130, "damage": 10, "speed": 8.25, "jump": 12},
        "gameplay_stats": {
            "hp": 150, "damage": 10, "story_speed": 7.5,
            "duel_speed": 4.5, "jump": 11,
        },
    },
    {
        "id": 2,
        "ability": "witch",
        "display_name": "Witch",
        "image_key": "char_2_img",
        "image_position": (75, 110),
        "stats_position": (575, 150),
        "display_stats": {"hp": 150, "damage": 10, "speed": 7.5, "jump": 11},
        "gameplay_stats": {
            "hp": 130, "damage": 10, "story_speed": 8.25,
            "duel_speed": 5.25, "jump": 12,
        },
    },
    {
        "id": 3,
        "ability": "knight",
        "display_name": "Knight",
        "image_key": "char_3_img",
        "image_position": (800, 110),
        "stats_position": (940, 150),
        "display_stats": {"hp": 130, "damage": 10, "speed": 7.5, "jump": 10},
        "gameplay_stats": {
            "hp": 130, "damage": 10, "story_speed": 7.5,
            "duel_speed": 4.5, "jump": 10,
        },
    },
    {
        "id": 4,
        "ability": "ox",
        "display_name": "Ox",
        "image_key": "char_4_img",
        "image_position": (435, 265),
        "stats_position": (210, 295),
        "display_stats": {"hp": 150, "damage": 8, "speed": 8, "jump": 11},
        "gameplay_stats": {
            "hp": 250, "damage": 15, "story_speed": 6.5,
            "duel_speed": 3.5, "jump": 9.5,
        },
    },
    {
        "id": 5,
        "ability": "archer",
        "display_name": "Archer",
        "image_key": "char_5_img",
        "image_position": (75, 265),
        "stats_position": (575, 295),
        "display_stats": {"hp": 250, "damage": 15, "speed": 6.5, "jump": 9.5},
        "gameplay_stats": {
            "hp": 150, "damage": 8, "story_speed": 8,
            "duel_speed": 5, "jump": 11,
        },
    },
    {
        "id": 6,
        "ability": "samurai",
        "display_name": "Samurai",
        "image_key": "char_6_img",
        "image_position": (800, 255),
        "stats_position": (940, 295),
        "display_stats": {"hp": 200, "damage": 12, "speed": 7, "jump": 9.75},
        "gameplay_stats": {
            "hp": 200, "damage": 12, "story_speed": 7,
            "duel_speed": 4, "jump": 9.75,
        },
    },
    {
        "id": 7,
        "ability": "samurai leader",
        "display_name": "Samurai Leader",
        "image_key": "char_7_img",
        "image_position": (435, 400),
        "stats_position": (210, 435),
        "display_stats": {"hp": 180, "damage": 10, "speed": 9, "jump": 12.25},
        "gameplay_stats": {
            "hp": 220, "damage": 11, "story_speed": 6.75,
            "duel_speed": 3.75, "jump": 11.5,
        },
    },
    {
        "id": 8,
        "ability": "werewolf",
        "display_name": "Werewolf",
        "image_key": "char_8_img",
        "image_position": (75, 400),
        "stats_position": (575, 435),
        "display_stats": {"hp": 220, "damage": 11, "speed": 6.75, "jump": 11.5},
        "gameplay_stats": {
            "hp": 100, "damage": 15, "story_speed": 10.5,
            "duel_speed": 7.5, "jump": 13,
        },
    },
    {
        "id": 9,
        "ability": "crow",
        "display_name": "Crow",
        "image_key": "char_9_img",
        "image_position": (800, 390),
        "stats_position": (940, 435),
        "display_stats": {"hp": 100, "damage": 15, "speed": 10.5, "jump": 13},
        "gameplay_stats": {
            "hp": 180, "damage": 10, "story_speed": 9,
            "duel_speed": 6, "jump": 12.25,
        },
    },
)
CHARACTERS_BY_ABILITY = {character["ability"]: character for character in CHARACTERS}

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BROWN = (165, 42, 42)
GRAY = (100, 100, 100)
HOVER_COLOR = (255, 0, 255)
TEXT_COLOR = (255, 255, 0)

_FONT_CACHE: dict[tuple[str, int], pygame.font.Font] = {}


def init_pygame() -> None:
    if not pygame.get_init():
        pygame.init()
    if pygame.mixer.get_init() is None:
        pygame.mixer.init()
    _FONT_CACHE.clear()


class LazyFont:
    def __init__(self, name: str, size: int) -> None:
        self.name = name
        self.font_size = size

    def render(
        self,
        text: str,
        antialias: bool,
        color: tuple[int, ...] | pygame.Color,
        background: tuple[int, ...] | pygame.Color | None = None,
    ) -> pygame.Surface:
        if not pygame.font.get_init():
            raise RuntimeError("Call init_pygame() before rendering text.")

        key = (self.name, self.font_size)
        font = _FONT_CACHE.get(key)
        if font is None:
            font = pygame.font.SysFont(self.name, self.font_size)
            _FONT_CACHE[key] = font
        return font.render(text, antialias, color, background)

    def size(self, text: str) -> tuple[int, int]:
        if not pygame.font.get_init():
            raise RuntimeError("Call init_pygame() before measuring text.")

        key = (self.name, self.font_size)
        font = _FONT_CACHE.get(key)
        if font is None:
            font = pygame.font.SysFont(self.name, self.font_size)
            _FONT_CACHE[key] = font
        return font.size(text)


font_large = LazyFont("arial", 60)
font_medium = LazyFont("arial", 40)
font_small = LazyFont("arial", 30)
