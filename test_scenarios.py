import itertools
import random

from type_chart import TYPE_CHART
from team_picker import (best_offense, worst_defense, speed_bonus,
                         effective_score, team_score, pick_team)


def mon(name, *types, speed=100, power=500):
    return {"name": name, "types": list(types),
            "power": power, "speed": speed}


# ---- 1. The speed math, with exact numbers ----

def test_faster_pokemon_gets_a_bonus_from_its_offense():
    mine = mon("sparky", "electric", speed=100)
    theirs = mon("squirt", "water", speed=50)
    assert best_offense(mine, theirs) == 2
    assert speed_bonus(mine, theirs, 1.0) == 1.0


def test_slower_pokemon_is_penalized_by_the_threat_it_faces():
    mine = mon("squirt", "water", speed=50)
    theirs = mon("sparky", "electric", speed=100)
    assert worst_defense(mine, theirs) == 2
    assert speed_bonus(mine, theirs, 1.0) == -1.0


def test_equal_speed_changes_nothing():
    mine = mon("a", "electric", speed=70)
    theirs = mon("b", "water", speed=70)
    assert speed_bonus(mine, theirs, 1.0) == 0


def test_weight_zero_ignores_speed_completely():
    mine = {"name": "a", "types": ["electric"], "power": 500}  # no speed
    theirs = {"name": "b", "types": ["water"], "power": 500}
    assert speed_bonus(mine, theirs, 0) == 0


# ---- 2. Scenarios where the right answer is obvious ----

def test_against_a_water_type_fire_is_picked_last():
    inventory = [mon("fire", "fire"), mon("normal", "normal"),
                 mon("electric", "electric"), mon("grass", "grass")]
    opponents = [mon("squirt", "water")]
    names = [m["name"] for m in pick_team(inventory, opponents, 4)]
    assert names == ["grass", "electric", "normal", "fire"]


def test_speed_can_change_the_pick_but_only_when_turned_on():
    inventory = [mon("slow_electric", "electric", speed=40),
                 mon("fast_electric", "electric", speed=120),
                 mon("grass", "grass", speed=80)]
    opponents = [mon("squirt", "water", speed=80)]

    without = pick_team(inventory, opponents, 1, speed_weight=0)
    with_speed = pick_team(inventory, opponents, 1, speed_weight=1.0)

    assert without[0]["name"] == "grass"
    assert with_speed[0]["name"] == "fast_electric"


# ---- 3. Rules that must always hold ----

def test_getting_faster_never_lowers_a_pokemons_score():
    theirs = mon("squirt", "water", speed=100)
    previous = None
    for speed in range(10, 201, 10):
        mine = mon("sparky", "electric", speed=speed)
        score = effective_score(mine, theirs, 0, speed_weight=1.0)
        if previous is not None:
            assert score >= previous
        previous = score


# ---- 4. Is the picker close to the best possible team? ----

def best_possible_score(inventory, opponents, size, backup, stats, speed):
    best = None
    for combo in itertools.combinations(inventory, min(size, len(inventory))):
        score = team_score(list(combo), opponents, backup, stats, speed)
        if best is None or score > best:
            best = score
    return best


def random_mon(rng, name):
    types = rng.sample(list(TYPE_CHART), rng.choice([1, 2]))
    return mon(name, *types, speed=rng.randint(20, 130),
               power=rng.randint(200, 900))


def test_picker_is_close_to_the_best_possible_team():
    rng = random.Random(1)
    runs = 60
    exact = 0
    for run in range(runs):
        inventory = [random_mon(rng, "inv" + str(i))
                     for i in range(rng.randint(8, 12))]
        opponents = [random_mon(rng, "opp" + str(i))
                     for i in range(rng.randint(3, 6))]

        team = pick_team(inventory, opponents, 6, 1.0, 1.0, 0.5)
        got = team_score(team, opponents, 1.0, 1.0, 0.5)
        best = best_possible_score(inventory, opponents, 6, 1.0, 1.0, 0.5)

        assert got <= best + 1e-9
        assert best - got < 1.0
        if best - got < 1e-9:
            exact += 1

    assert exact >= runs * 0.75


# ---- 5. Levels ----

def test_a_high_level_neutral_pokemon_beats_a_level_1_with_a_type_edge():
    from levels import with_level
    base = {"hp": 60, "attack": 60, "defense": 60, "special-attack": 60,
            "special-defense": 60, "speed": 60}
    veteran = with_level({"name": "veteran", "types": ["normal"],
                          "base_stats": base}, 80)
    rookie = with_level({"name": "rookie", "types": ["grass"],
                         "base_stats": base}, 1)
    squirt = with_level({"name": "squirt", "types": ["water"],
                         "base_stats": base}, 50)

    # With levels ignored, the type edge wins. With levels counted, it loses.
    assert pick_team([veteran, rookie], [squirt], 1, 0, 0, 0)[0]["name"] == "rookie"
    assert pick_team([veteran, rookie], [squirt], 1, 0, 1.0, 0)[0]["name"] == "veteran"