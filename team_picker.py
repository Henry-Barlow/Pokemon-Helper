import math

from levels import DEFAULT_LEVEL, with_level
from pokeapi import get_pokemon
from type_chart import get_multiplier


def offense_value(multiplier):
    # Soften 4x multipliers so they don't completely overshadow 2x coverage
    if multiplier >= 4:
        return 2.75
    return multiplier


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
    return offense_value(best_offense(mine, theirs)) - worst_defense(mine, theirs)


def overall_score(pokemon, opponents):
    # Total matchup score of one Pokemon against the whole opposing team
    total = 0
    for opponent in opponents:
        total = total + matchup_score(pokemon, opponent)
    return total


def speed_bonus(mine, theirs, speed_weight):
    # Whoever moves first gets to use their type advantage first.
    if speed_weight == 0:
        return 0
    if mine["speed"] > theirs["speed"]:
        return speed_weight * 0.5 * offense_value(best_offense(mine, theirs))
    if mine["speed"] < theirs["speed"]:
        return -speed_weight * 0.5 * worst_defense(mine, theirs)
    return 0


def strength_edge(mine, theirs):
    # How much stronger my Pokemon is than theirs once levels are counted,
    # on a log scale: +1 means about twice as strong, -1 about half as strong.
    ratio = mine["power"] / theirs["power"]
    return max(-3, min(3, math.log2(ratio)))


def effective_score(mine, theirs, strength_weight, speed_weight=0):
    total = matchup_score(mine, theirs) + speed_bonus(mine, theirs,
                                                      speed_weight)
    if strength_weight != 0:
        total += strength_weight * strength_edge(mine, theirs)
    return total

def shared_weakness_penalty(team, opponents):
    # Collect all attacking STAB types the enemy team uses
    enemy_types = set()
    for opp in opponents:
        for t in opp["types"]:
            enemy_types.add(t)

    penalty = 0
    for atk_type in enemy_types:
        weak_count = 0
        resist_count = 0
        for member in team:
            mult = get_multiplier(atk_type, member["types"])
            if mult >= 2:
                weak_count += 1
            elif mult < 1:
                resist_count += 1

        # Penalize if 3+ teammates are weak to an enemy STAB type, especially with no resist
        if weak_count >= 3:
            penalty += (weak_count - 2) * (0.75 if resist_count == 0 else 0.4)
    return penalty


def team_score(team, opponents, backup_weight=0, strength_weight=0,
               speed_weight=0):
    total = 0
    for opponent in opponents:
        scores = []
        for member in team:
            scores.append(effective_score(member, opponent,
                                          strength_weight, speed_weight))
        scores.sort(reverse=True)

        effective_decay = max(backup_weight, 0.05)
        for i, score in enumerate(scores):
            if i == 0:
                total += score
            else:
                total += (effective_decay ** i) * score

    total -= shared_weakness_penalty(team, opponents)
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
              backup_weight=0, strength_weight=0, speed_weight=0):
    team = []
    remaining = list(inventory)

    while len(team) < team_size and len(remaining) > 0:
        best_candidate = None
        best_key = None
        for candidate in remaining:
            candidate_team = team + [candidate]
            score = team_score(candidate_team, opponents,
                               backup_weight, strength_weight, speed_weight)
            key = (round(score, 6),
                   -shared_weakness_penalty(candidate_team, opponents))
            if best_key is None or key > best_key:
                best_key = key
                best_candidate = candidate
        team.append(best_candidate)
        remaining.remove(best_candidate)

    return team


def load_pokemon_list(names, levels=None):
    # Turn a list of names into Pokemon dictionaries at the given levels.
    # Returns the ones found and the names that weren't.
    if levels is None:
        levels = {}
    found = []
    not_found = []
    for name in names:
        if name.strip() == "":
            continue
        pokemon = get_pokemon(name)
        if pokemon is None:
            not_found.append(name.strip())
        else:
            level = levels.get(name, DEFAULT_LEVEL)
            found.append(with_level(pokemon, level))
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
