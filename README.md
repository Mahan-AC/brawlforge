> **Status: under maintenance.** This project is being cleaned up and refactored. The game is playable, but some parts of the code are still being reworked.

# Brawlforge

A 2D platformer brawler built with Python and Pygame. Pick one of nine fighters, fight through seven tile-based maps in story mode, face a three-phase boss that taunts you, or duel a friend in local two-player mode.

Started as a university Advanced Programming course project.

## Features

- **Story mode** across 7 maps with a difficulty setting
- **9 playable fighters** with different health, damage, speed and jump height
- **Two-player duel mode** on one keyboard, each player picks a fighter
- **Enemy variety:** weak shooters, strong dashers, freezing shooters and chasing bombs
- **Boss fight:** a three-phase boss that calls in reinforcements as its health drops
- **Boss taunts:** generated with an OpenAI-compatible chat API, with built-in taunts when no key is set, so the game works offline
- **Tutorial, pause menu, power-ups, traps and gifts**
- **Data-driven maps:** levels are CSV tile grids, configured in `src/engine/map_data.py`

## Getting started

Requires Python 3.10 or newer (developed on 3.13).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1      # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python run_game.py
```

### Optional: AI boss taunts

The game runs without an API key and uses built-in taunts. To enable generated taunts, set your key as an environment variable for the current session:

```powershell
$env:METIS_API_KEY = "your-key"      # macOS/Linux: export METIS_API_KEY="your-key"
python run_game.py
```

You can also set `METIS_API_BASE_URL` and `METIS_MODEL`. Never commit keys to the repository.

## Controls

Story mode

| Action | Keys |
| ------ | ---- |
| Move | `A` / `D` |
| Jump | `Space` |
| Aim / shoot | `W` or left mouse button |
| Attack | `F` or right mouse button |
| Special ability | `Left Shift` or middle mouse button |
| Pick up a power-up | `Q` |
| Open a gift | `G` |
| Pause / back | `Esc` |

Two-player duel

| Action | Player 1 | Player 2 |
| ------ | -------- | -------- |
| Move | `A` / `D` | `Left` / `Right` |
| Jump | `Space` | `Up` |
| Aim | `W` | `Right Ctrl` |
| Attack | `F` | `/` |
| Special ability | `Left Shift` | `Right Shift` |
| Pick up a power-up | `Q` | `Q` |

## Tests

The tests run without a window:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Project structure

```
run_game.py          entry point
config.py            settings, paths, character stats
src/
  utils.py           image, sound and music loading
  assets/            images and sounds
  engine/
    game.py          main loop and game states
    world.py         window, sounds and shared assets
    player.py        player and abilities
    enemy.py         base enemy class
    weak_shooter.py, strong_dasher.py, freezing_shooter.py, chasing_bomb.py
    boss_fight.py    the boss
    boss_waves.py    boss reinforcement waves per difficulty
    map_data.py      map configuration
    ai_handler.py    boss taunts via chat API (with fallback)
    taunts.py        built-in taunts
tests/               headless tests
```

## License

MIT, see [LICENSE](LICENSE).
