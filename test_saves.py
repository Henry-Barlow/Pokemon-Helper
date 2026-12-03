from saves import make_save_text, read_save_text

VALID = list("abcdefgh")


def test_round_trip():
    text = make_save_text(["a", "b"], ["c"])
    assert read_save_text(text, VALID) == (["a", "b"], ["c"])


def test_unknown_names_are_dropped():
    text = make_save_text(["a", "fakemon"], ["c"])
    assert read_save_text(text, VALID) == (["a"], ["c"])


def test_bad_files_return_none():
    assert read_save_text("not json at all", VALID) is None
    assert read_save_text('{"inventory": []}', VALID) is None
    assert read_save_text("[1, 2, 3]", VALID) is None


def test_opponents_are_capped_at_six():
    text = make_save_text(["a"], list("abcdefgh"))
    inventory, opponents = read_save_text(text, VALID)
    assert len(opponents) == 6