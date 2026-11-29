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


opponent = ask_for_types("Opponent's type(s): ")
show_matchups(opponent)