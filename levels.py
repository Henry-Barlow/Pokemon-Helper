# Assumptions used to turn base stats into real stats at a given level.
# IV 15 is roughly average; EV 0 means no extra training.
ASSUMED_IV = 15
ASSUMED_EV = 0
DEFAULT_LEVEL = 50


def stat_at_level(base, level, is_hp=False):
    # The standard formula used since Generation 3 (ignoring nature)
    core = (2 * base + ASSUMED_IV + ASSUMED_EV // 4) * level // 100
    if is_hp:
        return core + level + 10
    return core + 5


def battle_stats(base_stats, level):
    stats = {}
    for name, base in base_stats.items():
        stats[name] = stat_at_level(base, level, name == "hp")
    return stats


def with_level(pokemon, level):
    # Return a COPY of the Pokemon with its level and real stats added
    leveled = dict(pokemon)
    stats = battle_stats(pokemon["base_stats"], level)
    leveled["level"] = level
    leveled["battle_stats"] = stats
    leveled["speed"] = stats["speed"]
    leveled["power"] = sum(stats.values())
    return leveled