from saves import make_save_text, read_save_text

VALID = list("abcdefgh")


def test_round_trip_with_levels():
    text = make_save_text(["a", "b"], ["c"], {"a": 80, "b": 5}, {"c": 42})
    assert read_save_text(text, VALID) == (
        ["a", "b"], ["c"], {"a": 80, "b": 5}, {"c": 42})


def test_old_files_without_levels_still_load_at_level_50():
    text = '{"inventory": ["a"], "opponents": ["c"]}'
    assert read_save_text(text, VALID) == (["a"], ["c"], {"a": 50}, {"c": 50})


def test_bad_levels_fall_back_to_the_default():
    text = make_save_text(["a", "b", "c"], ["d"],
                          {"a": 0, "b": 250, "c": "high"}, {"d": 12.5})
    result = read_save_text(text, VALID)
    assert result[2] == {"a": 50, "b": 50, "c": 50}
    assert result[3] == {"d": 50}


def test_unknown_names_are_dropped():
    text = make_save_text(["a", "fakemon"], ["c"])
    inventory, opponents, my_levels, opponent_levels = read_save_text(text, VALID)
    assert inventory == ["a"]
    assert "fakemon" not in my_levels


def test_bad_files_return_none():
    assert read_save_text("not json at all", VALID) is None
    assert read_save_text('{"inventory": []}', VALID) is None
    assert read_save_text("[1, 2, 3]", VALID) is None
    assert read_save_text(
        '{"inventory": ["a"], "opponents": [], "my_levels": 5}', VALID) is None


def test_opponents_are_capped_at_six():
    text = make_save_text(["a"], list("abcdefgh"))
    opponents = read_save_text(text, VALID)[1]
    assert len(opponents) == 6