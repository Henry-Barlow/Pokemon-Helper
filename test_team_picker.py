from type_chart import TYPE_CHART, get_multiplier
from team_picker import (best_offense, worst_defense, matchup_score,
                         team_score, pick_team)


def mon(name, *types):
    # Build a fake Pokemon. Every one gets the same stat total,
    # so these tests only check type logic (no internet needed).
    return {"name": name, "types": list(types), "stat_total": 450}


def find(name, pokemon_list):
    for pokemon in pokemon_list:
        if pokemon["name"] == name:
            return pokemon


INVENTORY = [
    mon("bulbasaur", "grass", "poison"),
    mon("ekans", "poison"),
    mon("magneton", "electric", "steel"),
    mon("magmar", "fire"),
    mon("mareep", "electric"),
    mon("hitmontop", "fighting"),
    mon("breloom", "grass", "fighting"),
    mon("grumpig", "psychic"),
    mon("tropius", "grass", "flying"),
    mon("staravia", "normal", "flying"),
    mon("bonsly", "rock"),
    mon("stoutland", "normal"),
    mon("whimsicott", "grass", "fairy"),
    mon("escavalier", "bug", "steel"),
]

OPPONENTS = [
    mon("ivysaur", "grass", "poison"),
    mon("psyduck", "water"),
    mon("slowbro", "water", "psychic"),
    mon("doduo", "normal", "flying"),
    mon("seel", "water"),
    mon("krabby", "water"),
]


def test_chart_has_18_types():
    assert len(TYPE_CHART) == 18


def test_chart_has_no_typos():
    for attacker, matchups in TYPE_CHART.items():
        for defender in matchups:
            assert defender in TYPE_CHART


def test_chart_multipliers_are_valid():
    for attacker, matchups in TYPE_CHART.items():
        for multiplier in matchups.values():
            assert multiplier in (0, 0.5, 2)


def test_known_multipliers():
    assert get_multiplier("ground", ["flying"]) == 0
    assert get_multiplier("ice", ["dragon", "flying"]) == 4
    assert get_multiplier("fire", ["water", "rock"]) == 0.25
    assert get_multiplier("electric", ["ground", "flying"]) == 0


def test_magneton_vs_doduo():
    magneton = find("magneton", INVENTORY)
    doduo = find("doduo", OPPONENTS)
    assert best_offense(magneton, doduo) == 2
    assert worst_defense(magneton, doduo) == 0.5
    assert matchup_score(magneton, doduo) == 1.5


def test_four_times_weakness_is_punished_harder():
    whimsicott = find("whimsicott", INVENTORY)
    ivysaur = find("ivysaur", OPPONENTS)
    assert worst_defense(whimsicott, ivysaur) == 4
    assert matchup_score(whimsicott, ivysaur) == -3.5


def test_picker_regression_on_known_example():
    # The team the picker chose with the sliders at 0
    team = pick_team(INVENTORY, OPPONENTS)
    names = [member["name"] for member in team]
    assert names == ["magneton", "tropius", "staravia",
                     "mareep", "bulbasaur", "escavalier"]


def test_picker_respects_team_size_and_has_no_duplicates():
    team = pick_team(INVENTORY, OPPONENTS, team_size=4)
    names = [member["name"] for member in team]
    assert len(names) == 4
    assert len(set(names)) == 4


def test_small_inventory_returns_everyone():
    assert len(pick_team(INVENTORY[:3], OPPONENTS)) == 3


def test_adding_a_teammate_never_lowers_the_score():
    team = pick_team(INVENTORY, OPPONENTS, backup_weight=1.0, stat_weight=1.0)
    previous = None
    for size in range(1, len(team) + 1):
        score = team_score(team[:size], OPPONENTS, 1.0, 1.0)
        if previous is not None:
            assert score >= previous
        previous = score