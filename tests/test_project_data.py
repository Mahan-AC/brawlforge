import random
import time
from types import SimpleNamespace

import pygame
from config import CHARACTERS, CHARACTERS_BY_ABILITY
from src.engine.game import Game
from src.engine.map_data import MAPS
from src.engine.taunts import FALLBACK_TAUNTS
from src.engine.weak_shooter import WeakShooter


def test_character_table_contains_all_displayed_stats():
    expected_stats = (
        (130, 10, 8.25, 12),
        (150, 10, 7.5, 11),
        (130, 10, 7.5, 10),
        (150, 8, 8, 11),
        (250, 15, 6.5, 9.5),
        (200, 12, 7, 9.75),
        (180, 10, 9, 12.25),
        (220, 11, 6.75, 11.5),
        (100, 15, 10.5, 13),
    )

    assert len(CHARACTERS) == 9
    assert len(CHARACTERS_BY_ABILITY) == 9
    for character, expected in zip(CHARACTERS, expected_stats):
        stats = character["display_stats"]
        assert (stats["hp"], stats["damage"], stats["speed"], stats["jump"]) == expected
        assert all(value > 0 for value in character["gameplay_stats"].values())


def test_map_configuration_has_seven_valid_tile_sets():
    assert len(MAPS) == 7
    assert [map_config["id"] for map_config in MAPS] == list(range(1, 8))
    assert all(map_config["tile_count"] > 0 for map_config in MAPS)
    assert all(map_config["tileset"] and map_config["csv"] for map_config in MAPS)


def test_two_player_map_halves_have_no_story_enemies(monkeypatch):
    monkeypatch.setattr(Game, "show_loading_screen", lambda self: None)
    game = Game()
    game.selected_character = None

    for map_config in MAPS:
        for half in ("a", "b"):
            game.enemies = []
            game.load_tile_images(map_config["tile_count"], map_config["state"])
            game.build_map(map_config["id"], two=True, half=half, diff="normal")

            assert game.enemies == []
            assert len(game.powerups) == map_config["powerup_count"]
            assert game.static_map_surface is not None


def test_solo_map_builds_keep_original_structure_counts(monkeypatch):
    expected_counts = (
        (331, 275, 5, 5),
        (345, 281, 5, 5),
        (355, 270, 5, 5),
        (360, 280, 2, 5),
        (430, 321, 2, 10),
        (382, 319, 10, 5),
        (388, 274, 1, 5),
    )
    monkeypatch.setattr(Game, "show_loading_screen", lambda self: None)
    game = Game()
    game.selected_character = None

    for map_config, expected in zip(MAPS, expected_counts):
        random.seed(2468 + map_config["id"])
        game.load_tile_images(map_config["tile_count"], map_config["state"])
        game.build_map(map_config["id"], diff="normal")
        actual = (
            len(game.tile_surfaces),
            len(game.map_blocks),
            len(game.enemies),
            len(game.powerups),
        )
        assert actual == expected


def test_black_hole_moves_and_removes_passed_objects(monkeypatch):
    monkeypatch.setattr(Game, "show_loading_screen", lambda self: None)
    game = Game()
    game.screen = pygame.Surface((1280, 720))
    game.bh_og = pygame.Surface((1, 1))
    game.last_change_time = time.time()
    game.enemies = [
        SimpleNamespace(rect=pygame.Rect(0, 0, 20, 20)),
        SimpleNamespace(rect=pygame.Rect(120, 0, 20, 20)),
    ]
    game.powerups = [
        SimpleNamespace(rect=pygame.Rect(0, 0, 20, 20)),
        SimpleNamespace(rect=pygame.Rect(120, 0, 20, 20)),
    ]
    black_hole = SimpleNamespace(
        type="black hole",
        active=True,
        rect=pygame.Rect(100, 0, 20, 20),
    )
    projectile = SimpleNamespace(
        type="arrow",
        rect=pygame.Rect(120, 0, 20, 20),
    )
    game.enemy_projectiles = [black_hole, projectile]
    character = SimpleNamespace(rect=pygame.Rect(120, 0, 20, 20))

    game._handle_black_hole(character)

    assert len(game.enemies) == 1
    assert game.enemies[0].rect.x == 117
    assert len(game.powerups) == 1
    assert game.powerups[0].rect.x == 119
    assert projectile.rect.x == 119
    assert character.rect.x == 119
    assert black_hole.active


def test_weak_shooter_uses_normalized_game_light_image():
    game = SimpleNamespace(
        light_img=pygame.Surface((30, 30)),
        enemy_projectiles=[],
    )
    target = SimpleNamespace(rect=pygame.Rect(120, 100, 20, 40))
    platform = SimpleNamespace(rect=pygame.Rect(0, 141, 400, 40))
    shooter = WeakShooter(
        pygame.Surface((20, 40)),
        100,
        100,
        20,
        40,
        [platform],
        target,
        game,
    )

    shooter.patrol()

    assert len(game.enemy_projectiles) == 1
    assert game.enemy_projectiles[0].image.get_size() == (30, 30)


def test_wrap_text_handles_short_long_and_oversized_words():
    from config import font_small

    wrapped = Game.wrap_text(None, "tiny text wraps", font_small, 55)
    oversized = Game.wrap_text(None, "supercalifragilistic next", font_small, 10)

    assert wrapped
    assert all(line for line in wrapped)
    assert oversized[0] == "supercalifragilistic"
    assert all(line for line in oversized)


def test_taunt_fallback_has_lines_for_each_boss_phase():
    assert set(FALLBACK_TAUNTS) == {1, 2, 3}
    assert all(len(lines) >= 2 for lines in FALLBACK_TAUNTS.values())


def test_map_loader_reads_csv_and_reports_missing_files(tmp_path):
    map_file = tmp_path / "small_map.csv"
    map_file.write_text("1,2\n3,4\n", encoding="utf-8")

    assert Game.load_map(None, map_file) == [[1, 2], [3, 4]]

    missing_file = tmp_path / "missing.csv"
    try:
        Game.load_map(None, missing_file)
    except FileNotFoundError as error:
        assert str(missing_file) in str(error)
    else:
        raise AssertionError("Expected missing map file to raise FileNotFoundError")
