import json


def make_save_text(inventory, opponents):
    return json.dumps({"inventory": inventory, "opponents": opponents},
                      indent=2)


def read_save_text(text, valid_names):
    # Returns (inventory, opponents), or None if the file isn't usable.
    valid = set(valid_names)
    try:
        data = json.loads(text)
        inventory = [name for name in data["inventory"] if name in valid]
        opponents = [name for name in data["opponents"] if name in valid][:6]
    except (ValueError, KeyError, TypeError):
        return None
    return inventory, opponents