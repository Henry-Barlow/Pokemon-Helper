from levels import stat_at_level, battle_stats, with_level

PIKACHU = {"name": "pikachu", "types": ["electric"],
           "base_stats": {"hp": 35, "attack": 55, "defense": 40,
                          "special-attack": 50, "special-defense": 50,
                          "speed": 90}}


def test_known_stat_values():
    assert stat_at_level(100, 100) == 220             # (200+15)*100/100 + 5
    assert stat_at_level(100, 50) == 112              # (200+15)*50/100 + 5
    assert stat_at_level(35, 50, is_hp=True) == 102   # 42 + 50 + 10


def test_level_one_stats_are_tiny():
    assert stat_at_level(100, 1) == 7
    assert stat_at_level(35, 1, is_hp=True) == 11


def test_higher_level_never_lowers_a_stat():
    previous = 0
    for level in range(1, 101):
        value = stat_at_level(90, level)
        assert value >= previous
        previous = value


def test_battle_stats_covers_every_stat():
    stats = battle_stats(PIKACHU["base_stats"], 50)
    assert set(stats) == set(PIKACHU["base_stats"])


def test_with_level_returns_a_copy_and_uses_leveled_speed():
    leveled = with_level(PIKACHU, 50)
    assert "level" not in PIKACHU                     # original untouched
    assert leveled["level"] == 50
    assert leveled["speed"] == stat_at_level(90, 50) == 102
    assert leveled["power"] == sum(leveled["battle_stats"].values())


def test_same_pokemon_at_two_levels_stay_independent():
    low = with_level(PIKACHU, 5)
    high = with_level(PIKACHU, 80)
    assert low["power"] < high["power"]
    assert low["level"] == 5 and high["level"] == 80