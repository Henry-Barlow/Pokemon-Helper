from type_chart import get_multiplier
from pokeapi import get_pokemon


def matchup_score(mine, theirs):
    # How well one of my Pokemon does against one opposing Pokemon.
    # Higher is better. Same idea as before: offense minus defense.
    best_offense = 0
    for my_type in mine["types"]:
        multiplier = get_multiplier(my_type, theirs["types"])
        if multiplier > best_offense:
            best_offense = multiplier

    worst_defense = 0
    for their_type in theirs["types"]:
        multiplier = get_multiplier(their_type, mine["types"])
        if multiplier > worst_defense:
            worst_defense = multiplier

    return best_offense - worst_defense


def overall_score(pokemon, opponents):
    # Total matchup score of one Pokemon against the whole opposing team
    total = 0
    for opponent in opponents:
        total = total + matchup_score(pokemon, opponent)
    return total


def team_score(team, opponents):
    # For each opponent, take my team's BEST answer, then add those up
    total = 0
    for opponent in opponents:
        best = None
        for member in team:
            score = matchup_score(member, opponent)
            if best is None or score > best:
                best = score
        total = total + best
    return total


def pick_team(inventory, opponents, team_size=6):
    team = []
    remaining = list(inventory)

    while len(team) < team_size and len(remaining) > 0:
        best_candidate = None
        best_key = None
        for candidate in remaining:
            key = (team_score(team + [candidate], opponents),
                   overall_score(candidate, opponents))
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