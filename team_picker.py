from type_chart import get_multiplier
from pokeapi import get_pokemon


def best_offense(mine, theirs):
    # Best multiplier any of my types gets against the opposing Pokemon
    best = 0
    for my_type in mine["types"]:
        multiplier = get_multiplier(my_type, theirs["types"])
        if multiplier > best:
            best = multiplier
    return best


def worst_defense(mine, theirs):
    # Worst multiplier any of the opposing Pokemon's types gets against me
    worst = 0
    for their_type in theirs["types"]:
        multiplier = get_multiplier(their_type, mine["types"])
        if multiplier > worst:
            worst = multiplier
    return worst


def matchup_score(mine, theirs):
    return best_offense(mine, theirs) - worst_defense(mine, theirs)


def overall_score(pokemon, opponents):
    # Total matchup score of one Pokemon against the whole opposing team
    total = 0
    for opponent in opponents:
        total = total + matchup_score(pokemon, opponent)
    return total

def effective_score(mine, theirs, stat_weight):
    # Type matchup score, plus a bonus (or penalty) for overall strength.
    # 450 is roughly an average Pokemon's total base stats.
    stat_points = (mine["stat_total"] - 450) / 100
    if stat_points > 0.3:
        stat_points = 0.3
    return matchup_score(mine, theirs) + stat_weight * stat_points

def team_score(team, opponents, backup_weight=0, stat_weight=0):
    # For each opponent: my best answer, plus a fraction of my second-best
    total = 0
    for opponent in opponents:
        scores = []
        for member in team:
            scores.append(effective_score(member, opponent, stat_weight))
        scores.sort(reverse=True)

        total = total + scores[0]
        if len(scores) > 1:
            total = total + backup_weight * scores[1]
    return total

def format_multiplier(value):
    # Show 4 instead of 4.0, but keep 0.5 and 0.25 as they are
    if value == int(value):
        return str(int(value))
    return str(value)


def build_matchup_table(team, opponents):
    # One row per teammate, one column per opponent
    table = []
    for member in team:
        row = {"Your Pokemon": member["name"]}
        for opponent in opponents:
            offense = format_multiplier(best_offense(member, opponent))
            defense = format_multiplier(worst_defense(member, opponent))
            row[opponent["name"]] = "hits " + offense + "x / takes " + defense + "x"
        table.append(row)
    return table

def pick_team(inventory, opponents, team_size=6,
              backup_weight=0, stat_weight=0):
    team = []
    remaining = list(inventory)

    while len(team) < team_size and len(remaining) > 0:
        best_candidate = None
        best_key = None
        for candidate in remaining:
            score = team_score(team + [candidate], opponents,
                               backup_weight, stat_weight)
            key = (round(score, 6), overall_score(candidate, opponents))
            if best_key is None or key > best_key:
                best_key = key
                best_candidate = candidate
        team.append(best_candidate)
        remaining.remove(best_candidate)

    return team


def load_pokemon_list(names):
    # Turn a list of names into Pokemon dictionaries.
    # Returns the ones found and the names that weren't.
    found = []
    not_found = []
    for name in names:
        if name.strip() == "":
            continue
        pokemon = get_pokemon(name)
        if pokemon is None:
            not_found.append(name.strip())
        else:
            found.append(pokemon)
    return found, not_found

def safe_answers(team, opponent):
    # Teammates that hit the opponent for 2x or more without taking more than 1x back
    names = []
    for member in team:
        if (best_offense(member, opponent) >= 2
                and worst_defense(member, opponent) <= 1):
            names.append(member["name"])
    return names

if __name__ == "__main__":
    inventory_text = input("Your Pokemon (separated by commas): ")
    opponent_text = input("Opponent's team (separated by commas): ")

    inventory, missing_mine = load_pokemon_list(inventory_text.split(","))
    opponents, missing_theirs = load_pokemon_list(opponent_text.split(","))

    for name in missing_mine + missing_theirs:
        print("Couldn't find:", name)

    if len(inventory) == 0 or len(opponents) == 0:
        print("Need at least one Pokemon on each side.")
    else:
        team = pick_team(inventory, opponents)
        print()
        print("Your team, in pick order:")
        for member in team:
            print("-", member["name"], "/".join(member["types"]))