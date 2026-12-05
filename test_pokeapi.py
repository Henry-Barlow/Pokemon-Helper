from pokeapi import parse_pokemon


def test_parse_pokemon_reads_types_stats_and_speed():
    data = {
        "name": "pikachu",
        "types": [{"slot": 1, "type": {"name": "electric"}}],
        "stats": [
            {"base_stat": 35, "stat": {"name": "hp"}},
            {"base_stat": 90, "stat": {"name": "speed"}},
        ],
        "sprites": {"front_default": "http://example.com/p.png"},
    }
    assert parse_pokemon(data) == {
        "name": "pikachu",
        "types": ["electric"],
        "sprite": "http://example.com/p.png",
        "base_stats": {"hp": 35, "speed": 90},
        "stat_total": 125,
        "speed": 90,
    }