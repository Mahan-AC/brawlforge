from src.engine.boss_waves import BOSS_WAVES, DEFAULT_BOSS_WAVES

KINDS = {"weak", "freezing", "dasher", "bombs", "boss_clone"}


def test_every_difficulty_has_ordered_unique_waves():
    for waves in [*BOSS_WAVES.values(), DEFAULT_BOSS_WAVES]:
        thresholds = [wave.health_threshold for wave in waves]
        assert thresholds == sorted(thresholds, reverse=True)
        assert len({wave.wave_id for wave in waves}) == len(waves)
        assert all(spawn.kind in KINDS for wave in waves for spawn in wave.spawns)
