from team_picker import offense_value, shared_weakness_penalty, strength_edge, effective_score


def mon(name, *types, speed=100, power=500):
    return {"name": name, "types": list(types),
            "power": power, "speed": speed}

def test_four_times_offense_is_softened():
    assert offense_value(4) == 2.75
    assert offense_value(2) == 2
    assert offense_value(0.5) == 0.5


def test_no_penalty_when_fewer_than_three_are_weak():
    team = [mon("a", "grass"), mon("b", "grass"), mon("c", "water")]
    opponents = [mon("flame", "fire")]
    assert shared_weakness_penalty(team, opponents) == 0


def test_three_weak_and_no_resist_costs_075():
    team = [mon("a", "grass"), mon("b", "bug"), mon("c", "ice")]
    opponents = [mon("flame", "fire")]
    assert shared_weakness_penalty(team, opponents) == 0.75


def test_three_weak_with_a_resist_costs_less():
    team = [mon("a", "grass"), mon("b", "bug"), mon("c", "ice"),
            mon("d", "water")]
    opponents = [mon("flame", "fire")]
    assert shared_weakness_penalty(team, opponents) == 0.4

def test_equal_power_gives_no_strength_edge():
    assert strength_edge(mon("a", "fire", power=500),
                         mon("b", "water", power=500)) == 0


def test_double_power_is_one_point_and_half_power_is_minus_one():
    assert strength_edge(mon("a", "fire", power=1000),
                         mon("b", "water", power=500)) == 1
    assert strength_edge(mon("a", "fire", power=250),
                         mon("b", "water", power=500)) == -1


def test_strength_edge_is_capped_at_three_either_way():
    assert strength_edge(mon("a", "fire", power=100000),
                         mon("b", "water", power=500)) == 3
    assert strength_edge(mon("a", "fire", power=1),
                         mon("b", "water", power=500)) == -3


def test_strength_weight_zero_ignores_power():
    mine = {"name": "a", "types": ["fire"], "speed": 100}   # no power key
    theirs = {"name": "b", "types": ["grass"], "speed": 100}
    assert effective_score(mine, theirs, 0) == 2 - 0.5