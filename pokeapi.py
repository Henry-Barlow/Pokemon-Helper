import requests

API_URL = "https://pokeapi.co/api/v2/pokemon/"
_cache = {}


def parse_pokemon(data):
    types = []
    for slot in data["types"]:
        types.append(slot["type"]["name"])

    base_stats = {}
    for stat in data["stats"]:
        base_stats[stat["stat"]["name"]] = stat["base_stat"]

    return {
        "name": data["name"],
        "types": types,
        "sprite": data["sprites"]["front_default"],
        "base_stats": base_stats,
        "stat_total": sum(base_stats.values()),
        "speed": base_stats.get("speed", 0),
    }


def get_pokemon(name):
    name = name.strip().lower().replace(" ", "-")
    if name == "":
        return None

    if name in _cache:
        return _cache[name]

    try:
        response = requests.get(API_URL + name, timeout=10)
    except requests.exceptions.RequestException:
        return None

    if response.status_code != 200:
        return None

    pokemon = parse_pokemon(response.json())
    _cache[name] = pokemon
    return pokemon
        

def get_all_pokemon_names():
    # One request returns every Pokemon name (well over a thousand)
    try:
        response = requests.get(API_URL + "?limit=2000", timeout=10)
    except requests.exceptions.RequestException:
        return []

    if response.status_code != 200:
        return []

    data = response.json()
    names = []
    for entry in data["results"]:
        names.append(entry["name"])
    return names


if __name__ == "__main__":
    print(get_pokemon("mudkip"))
    print(get_pokemon("notapokemon"))