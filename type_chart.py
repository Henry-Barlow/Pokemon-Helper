# Starter type chart: attacking type -> {defending type: multiplier}
# Any matchup not listed is normal damage (1x).
TYPE_CHART = {
    "fire":  {"grass": 2, "water": 0.5, "fire": 0.5},
    "water": {"fire": 2, "grass": 0.5, "water": 0.5},
    "grass": {"water": 2, "fire": 0.5, "grass": 0.5},
    "electric": {"water": 2, "grass": 0.5, "electric": 0.5},
}

def get_multiplier(attack_type, defender_types):
    # Multiply the effect of the attack against each of the defender's types
    total = 1
    for defender_type in defender_types:
        total = total * TYPE_CHART[attack_type].get(defender_type, 1)
    return total


print(get_multiplier("fire", ["grass"]))
print(get_multiplier("fire", ["grass", "water"]))
print(get_multiplier("fire", ["water", "fire"]))
print(get_multiplier("grass", ["water", "fire"]))
print(get_multiplier("water", ["water"]))
