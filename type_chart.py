# Starter type chart: attacking type -> {defending type: multiplier}
# Any matchup not listed is normal damage (1x).
TYPE_CHART = {
    "fire":  {"grass": 2, "water": 0.5, "fire": 0.5},
    "water": {"fire": 2, "grass": 0.5, "water": 0.5},
    "grass": {"water": 2, "fire": 0.5, "grass": 0.5},
    "electric": {"water": 2, "grass": 0.5, "electric": 0.5},
}

print(TYPE_CHART["fire"]["grass"])
print(TYPE_CHART["water"]["grass"])
print(TYPE_CHART["fire"].get("electric", 1))
print(TYPE_CHART["electric"]["water"])
