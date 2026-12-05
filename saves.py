import json

from levels import DEFAULT_LEVEL


def make_save_text(inventory, opponents, my_levels=None,
                   opponent_levels=None):
    return json.dumps({
        "inventory": inventory,
        "opponents": opponents,
        "my_levels": my_levels or {},
        "opponent_levels": opponent_levels or {},
    }, indent=2)


def clean_levels(levels, names):
    # One level per name: a whole number from 1 to 100, else the default
    cleaned = {}
    for name in names:
        level = levels.get(name, DEFAULT_LEVEL)
        if isinstance(level, int) and 1 <= level <= 100:
            cleaned[name] = level
        else:
            cleaned[name] = DEFAULT_LEVEL
    return cleaned


def read_save_text(text, valid_names):
    # Returns (inventory, opponents, my_levels, opponent_levels),
    # or None if the file isn't usable.
    valid = set(valid_names)
    try:
        data = json.loads(text)
        inventory = [name for name in data["inventory"] if name in valid]
        opponents = [name for name in data["opponents"] if name in valid][:6]
        my_levels = clean_levels(data.get("my_levels", {}), inventory)
        opponent_levels = clean_levels(data.get("opponent_levels", {}),
                                       opponents)
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
    return inventory, opponents, my_levels, opponent_levels