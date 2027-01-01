"""Boss-fight reinforcement waves, one table per difficulty.

Each wave is (health threshold, wave id, spawns). The first wave in a table whose
threshold has been reached and whose id has not fired yet spawns its enemies.
Wave ids are only used to remember which waves already fired.
"""

from dataclasses import dataclass, field

from config import TILE_SIZE


@dataclass(frozen=True)
class Spawn:
    """One enemy (or group of enemies) to add to the arena."""

    kind: str  # "weak", "freezing", "dasher", "bombs" or "boss_clone"
    x: int = 0
    y: int = 0
    patrol_left: int = 0
    patrol_right: int = 0
    count: int = 1
    options: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Wave:
    health_threshold: int
    wave_id: int
    spawns: tuple


def weak(x, y, patrol_left, patrol_right):
    return Spawn("weak", x, y, patrol_left, patrol_right)


def freezing(x, y, patrol_left, patrol_right):
    return Spawn("freezing", x, y, patrol_left, patrol_right)


def dasher():
    return Spawn("dasher")


def bombs(count):
    return Spawn("bombs", count=count)


def boss_clone(**options):
    return Spawn("boss_clone", options={"who": True, **options})


def wave(threshold, wave_id, *spawns):
    return Wave(threshold, wave_id, spawns)


BOSS_WAVES = {
    "easy": (
        wave(450, 950, weak(10, 325, 10, 2 * TILE_SIZE + 10)),
        wave(350, 850, bombs(1)),
        wave(250, 750, freezing(2360, -18, 2360, 2 * TILE_SIZE + 2340)),
        wave(150, 650, dasher()),
        wave(
            80,
            550,
            weak(1170, 445, 1170, 5 * TILE_SIZE + 1170),
            weak(1750, 525, 1750, 2 * TILE_SIZE + 1750),
            weak(1700, 125, 1670, 7 * TILE_SIZE + 1700),
        ),
        wave(60, 450, bombs(2)),
    ),
    "normal": (
        wave(
            950,
            950,
            weak(10, 325, 10, 2 * TILE_SIZE + 10),
            weak(580, 445, 580, 580 + 3 * TILE_SIZE),
            weak(1170, 445, 1170, 5 * TILE_SIZE + 1170),
        ),
        wave(850, 850, bombs(2)),
        wave(
            750,
            750,
            freezing(2360, -18, 2360, 2 * TILE_SIZE + 2340),
            freezing(1155, -18, 1155, 1155 + 2 * TILE_SIZE),
        ),
        wave(650, 650, dasher()),
        wave(
            550,
            550,
            weak(580, 445, 580, 580 + 3 * TILE_SIZE),
            weak(1170, 445, 1170, 5 * TILE_SIZE + 1170),
            weak(1750, 525, 1750, 2 * TILE_SIZE + 1750),
            weak(1700, 125, 1670, 7 * TILE_SIZE + 1700),
        ),
        wave(450, 450, bombs(4)),
        wave(
            350,
            350,
            freezing(2360, -18, 2360, 2 * TILE_SIZE + 2340),
            freezing(1155, -18, 1155, 1155 + 2 * TILE_SIZE),
        ),
        wave(250, 250, dasher()),
        wave(150, 150, boss_clone(d=False)),
    ),
    "hard": (
        wave(
            1450,
            950,
            weak(10, 325, 10, 2 * TILE_SIZE + 10),
            weak(580, 445, 580, 580 + 3 * TILE_SIZE),
            weak(1170, 445, 1170, 5 * TILE_SIZE + 1170),
        ),
        wave(1350, 850, bombs(3)),
        wave(
            1100,
            750,
            freezing(2360, -18, 2360, 2 * TILE_SIZE + 2340),
            freezing(1155, -18, 1155, 1155 + 2 * TILE_SIZE),
        ),
        wave(1000, 650, dasher()),
        wave(
            800,
            550,
            weak(10, 325, 10, 2 * TILE_SIZE + 10),
            weak(580, 445, 580, 580 + 3 * TILE_SIZE),
            weak(1170, 445, 1170, 5 * TILE_SIZE + 1170),
            weak(1750, 525, 1750, 2 * TILE_SIZE + 1750),
            weak(1700, 125, 1670, 7 * TILE_SIZE + 1700),
        ),
        wave(600, 450, bombs(6)),
        wave(
            350,
            350,
            freezing(350, 340, 350, TILE_SIZE * 4 + 350),
            freezing(600, 140, 600, 590 + TILE_SIZE * 3),
            freezing(2360, -18, 2360, 2 * TILE_SIZE + 2340),
            freezing(1155, -18, 1155, 1155 + 2 * TILE_SIZE),
        ),
        wave(200, 250, dasher()),
        wave(100, 150, boss_clone(), boss_clone(d=False)),
    ),
    "nightmare": (
        wave(
            180,
            950,
            weak(10, 325, 10, 2 * TILE_SIZE + 10),
            weak(580, 445, 580, 580 + 3 * TILE_SIZE),
            weak(1170, 445, 1170, 5 * TILE_SIZE + 1170),
        ),
        wave(150, 850, bombs(2)),
        wave(
            120,
            750,
            freezing(2360, -18, 2360, 2 * TILE_SIZE + 2340),
            freezing(1155, -18, 1155, 1155 + 2 * TILE_SIZE),
        ),
        wave(90, 650, dasher()),
        wave(60, 150, boss_clone(), boss_clone(d=False)),
    ),
}

# Used when the difficulty is not one of the four above.
DEFAULT_BOSS_WAVES = (
    wave(
        950,
        950,
        weak(10, 325, 10, 2 * TILE_SIZE + 10),
        weak(580, 445, 580, 580 + 3 * TILE_SIZE),
        weak(1170, 445, 1170, 5 * TILE_SIZE + 1170),
    ),
    wave(850, 850, bombs(2)),
    wave(
        750,
        750,
        freezing(2360, -18, 2360, 2 * TILE_SIZE + 2340),
        freezing(1155, -18, 1155, 1155 + 2 * TILE_SIZE),
    ),
    wave(650, 650, dasher()),
    wave(
        550,
        550,
        weak(10, 325, 10, 2 * TILE_SIZE + 10),
        weak(580, 445, 580, 580 + 3 * TILE_SIZE),
        weak(1170, 445, 1170, 5 * TILE_SIZE + 1170),
        weak(1750, 525, 1750, 2 * TILE_SIZE + 1750),
        weak(1700, 125, 1670, 7 * TILE_SIZE + 1700),
    ),
    wave(450, 450, bombs(5)),
    wave(
        350,
        350,
        freezing(350, 340, 350, TILE_SIZE * 4 + 350),
        freezing(600, 140, 600, 590 + TILE_SIZE * 3),
        freezing(2360, -18, 2360, 2 * TILE_SIZE + 2340),
        freezing(1155, -18, 1155, 1155 + 2 * TILE_SIZE),
    ),
    wave(250, 250, dasher()),
    wave(150, 150, boss_clone(), boss_clone(d=False)),
)
