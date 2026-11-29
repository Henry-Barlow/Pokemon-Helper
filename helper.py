from type_chart import TYPE_CHART, get_multiplier


def ask_for_types(prompt):
    # Keep asking until the user enters 1 or 2 valid types
    while True:
        answer = input(prompt).lower()
        types = answer.replace(",", " ").split()

        valid = len(types) == 1 or len(types) == 2
        for pokemon_type in types:
            if pokemon_type not in TYPE_CHART:
                valid = False
        if len(types) == 2 and types[0] == types[1]:
            valid = False

        if valid:
            return types
        print("Please enter 1 or 2 valid types, like: water flying")


def show_matchups(defender_types):
    print()
    print("Attacking a", " / ".join(defender_types), "Pokemon:")
    for target in [4, 2, 1, 0.5, 0.25, 0]:
        matching = []
        for attack_type in TYPE_CHART:
            if get_multiplier(attack_type, defender_types) == target:
                matching.append(attack_type)
        if matching:
            print(str(target) + "x:", ", ".join(matching))


def build_team():
    team = {}
    print("Enter your team (up to 6). Press Enter on a blank name when done.")
    while len(team) < 6:
        name = input("Pokemon name: ").strip()
        if name == "":
            break
        team[name] = ask_for_types(name + "'s type(s): ")
    return team


def offense_score(my_types, opponent_types):
    # Best multiplier any of my types gets against the opponent
    best = 0
    for my_type in my_types:
        multiplier = get_multiplier(my_type, opponent_types)
        if multiplier > best:
            best = multiplier
    return best


def defense_score(my_types, opponent_types):
    # Worst multiplier any of the opponent's types gets against me
    worst = 0
    for opponent_type in opponent_types:
        multiplier = get_multiplier(opponent_type, my_types)
        if multiplier > worst:
            worst = multiplier
    return worst


def rank_team(team, opponent_types):
    results = []
    for name, my_types in team.items():
        offense = offense_score(my_types, opponent_types)
        defense = defense_score(my_types, opponent_types)
        score = offense - defense
        results.append((score, name, offense, defense))
    results.sort(reverse=True)
    return results


def show_ranking(results):
    print()
    print("Best picks against this opponent:")
    position = 1
    for score, name, offense, defense in results:
        print(str(position) + ".", name,
              "| hits for", str(offense) + "x",
              "| takes", str(defense) + "x")
        position = position + 1


def main():
    team = build_team()
    if len(team) == 0:
        print("No team entered.")
        return
    opponent = ask_for_types("Opponent's type(s): ")
    show_matchups(opponent)
    results = rank_team(team, opponent)
    show_ranking(results)


if __name__ == "__main__":
    main()