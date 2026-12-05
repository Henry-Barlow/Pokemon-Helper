from team_picker import offense_value, shared_weakness_penalty


def mon(name, *types, speed=100, stats=450):
    return {"name": name, "types": list(types),
            "stat_total": stats, "speed": speed}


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