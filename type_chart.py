# Full type chart: attacking type -> {defending type: multiplier}
# Any matchup not listed is normal damage (1x).
TYPE_CHART = {
    "normal":   {"rock": 0.5, "steel": 0.5, "ghost": 0},
    "fire":     {"grass": 2, "ice": 2, "bug": 2, "steel": 2,
                 "fire": 0.5, "water": 0.5, "rock": 0.5, "dragon": 0.5},
    "water":    {"fire": 2, "ground": 2, "rock": 2,
                 "water": 0.5, "grass": 0.5, "dragon": 0.5},
    "electric": {"water": 2, "flying": 2,
                 "electric": 0.5, "grass": 0.5, "dragon": 0.5, "ground": 0},
    "grass":    {"water": 2, "ground": 2, "rock": 2,
                 "fire": 0.5, "grass": 0.5, "poison": 0.5, "flying": 0.5,
                 "bug": 0.5, "dragon": 0.5, "steel": 0.5},
    "ice":      {"grass": 2, "ground": 2, "flying": 2, "dragon": 2,
                 "fire": 0.5, "water": 0.5, "ice": 0.5, "steel": 0.5},
    "fighting": {"normal": 2, "ice": 2, "rock": 2, "dark": 2, "steel": 2,
                 "poison": 0.5, "flying": 0.5, "psychic": 0.5, "bug": 0.5,
                 "fairy": 0.5, "ghost": 0},
    "poison":   {"grass": 2, "fairy": 2,
                 "poison": 0.5, "ground": 0.5, "rock": 0.5, "ghost": 0.5,
                 "steel": 0},
    "ground":   {"fire": 2, "electric": 2, "poison": 2, "rock": 2, "steel": 2,
                 "grass": 0.5, "bug": 0.5, "flying": 0},
    "flying":   {"grass": 2, "fighting": 2, "bug": 2,
                 "electric": 0.5, "rock": 0.5, "steel": 0.5},
    "psychic":  {"fighting": 2, "poison": 2,
                 "psychic": 0.5, "steel": 0.5, "dark": 0},
    "bug":      {"grass": 2, "psychic": 2, "dark": 2,
                 "fire": 0.5, "fighting": 0.5, "poison": 0.5, "flying": 0.5,
                 "ghost": 0.5, "steel": 0.5, "fairy": 0.5},
    "rock":     {"fire": 2, "ice": 2, "flying": 2, "bug": 2,
                 "fighting": 0.5, "ground": 0.5, "steel": 0.5},
    "ghost":    {"psychic": 2, "ghost": 2, "dark": 0.5, "normal": 0},
    "dragon":   {"dragon": 2, "steel": 0.5, "fairy": 0},
    "dark":     {"psychic": 2, "ghost": 2,
                 "fighting": 0.5, "dark": 0.5, "fairy": 0.5},
    "steel":    {"ice": 2, "rock": 2, "fairy": 2,
                 "fire": 0.5, "water": 0.5, "electric": 0.5, "steel": 0.5},
    "fairy":    {"fighting": 2, "dragon": 2, "dark": 2,
                 "fire": 0.5, "poison": 0.5, "steel": 0.5},
}

def get_multiplier(attack_type, defender_types):
    # Multiply the effect of the attack against each of the defender's types
    total = 1
    for defender_type in defender_types:
        total = total * TYPE_CHART[attack_type].get(defender_type, 1)
    return total

if __name__ == "__main__":

    # Self-check: make sure there are 18 types and no typos in defender names
    print("Number of types:", len(TYPE_CHART))
    for attacker, matchups in TYPE_CHART.items():
        for defender in matchups:
            if defender not in TYPE_CHART:
                print("Typo found:", attacker, "->", defender)

    # Spot tests
    print(get_multiplier("ground", ["flying"]))
    print(get_multiplier("ice", ["dragon", "flying"]))
    print(get_multiplier("fire", ["bug", "steel"]))
    print(get_multiplier("electric", ["ground", "flying"]))


