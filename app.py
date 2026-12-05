import pandas as pd
import streamlit as st

from levels import DEFAULT_LEVEL
from pokeapi import get_all_pokemon_names
from saves import make_save_text, read_save_text
from team_picker import (load_pokemon_list, pick_team, build_matchup_table,
                         team_score, safe_answers)

st.set_page_config(page_title="Pokemon Team Helper", page_icon="⚔️")

EXAMPLE_INVENTORY = [
    "bulbasaur", "ekans", "magneton", "magmar", "mareep", "hitmontop",
    "breloom", "grumpig", "tropius", "staravia", "bonsly", "stoutland",
    "whimsicott", "escavalier",
]
EXAMPLE_OPPONENTS = ["ivysaur", "psyduck", "slowbro", "doduo", "seel",
                     "krabby"]


@st.cache_data
def all_names():
    return get_all_pokemon_names()


def pretty_name(name):
    return name.replace("-", " ").title()


def refresh_level_tables():
    # When code (not the user) changes the lists, the level tables need to be
    # rebuilt. Bumping this number, which is part of each table's key, does it.
    st.session_state["table_version"] = (
        st.session_state.get("table_version", 0) + 1)


def load_example():
    st.session_state["my_pokemon"] = list(EXAMPLE_INVENTORY)
    st.session_state["opponent_pokemon"] = list(EXAMPLE_OPPONENTS)
    st.session_state["my_levels"] = {}
    st.session_state["opponent_levels"] = {}
    refresh_level_tables()


def load_saved_file():
    uploaded = st.session_state["save_file"]
    if uploaded is None:
        return
    result = read_save_text(uploaded.getvalue(), all_names())
    if result is None:
        st.session_state["load_ok"] = False
        return
    mine, theirs, my_levels, opponent_levels = result
    st.session_state["my_pokemon"] = mine
    st.session_state["opponent_pokemon"] = theirs
    st.session_state["my_levels"] = my_levels
    st.session_state["opponent_levels"] = opponent_levels
    st.session_state["load_ok"] = True
    refresh_level_tables()


def level_editor(selected, store_key):
    # Shows an editable table of levels for the selected Pokemon and returns
    # {name: level}. Levels are remembered in session_state, so they survive
    # changes to the list.
    store = st.session_state.setdefault(store_key, {})
    if len(selected) == 0:
        st.caption("Pick some Pokemon above first.")
        return {}

    table = pd.DataFrame(
        {
            "Pokemon": [pretty_name(name) for name in selected],
            "Level": [store.get(name, DEFAULT_LEVEL) for name in selected],
        },
        index=selected,
    )
    version = st.session_state.get("table_version", 0)
    edited = st.data_editor(
        table,
        key=store_key + "_table_" + str(version) + "_" + ",".join(selected),
        disabled=["Pokemon"],
        hide_index=True,
        column_config={
            "Level": st.column_config.NumberColumn(
                min_value=1, max_value=100, step=1),
        },
    )

    levels = {}
    for name, level in zip(selected, edited["Level"]):
        if pd.isna(level):
            level = store.get(name, DEFAULT_LEVEL)
        levels[name] = int(level)
        store[name] = int(level)
    return levels


def show_pokemon_row(pokemon_list):
    columns = st.columns(len(pokemon_list))
    for column, pokemon in zip(columns, pokemon_list):
        with column:
            if pokemon["sprite"]:
                st.image(pokemon["sprite"], width=96)
            st.write(pretty_name(pokemon["name"]))
            st.caption(" / ".join(pokemon["types"]) +
                       " | Lv " + str(pokemon["level"]) +
                       " | speed " + str(pokemon["speed"]))


st.title("Pokemon Team Helper")
st.write("Pick your Pokemon and your opponent's team, set their levels, and "
         "get the best team from your collection.")

names = all_names()
if len(names) == 0:
    all_names.clear()
    st.error("Couldn't load the Pokemon list. Try refreshing in a moment.")
    st.stop()

st.button("Load example team", on_click=load_example)

my_pokemon = st.multiselect(
    "Your Pokemon",
    names,
    key="my_pokemon",
    format_func=pretty_name,
    placeholder="Start typing a name...",
)
st.caption(str(len(my_pokemon)) + " Pokemon in your inventory")
with st.expander("Set levels for your Pokemon (default is "
                 + str(DEFAULT_LEVEL) + ")"):
    my_levels = level_editor(my_pokemon, "my_levels")

opponent_pokemon = st.multiselect(
    "Opponent's team",
    names,
    key="opponent_pokemon",
    format_func=pretty_name,
    max_selections=6,
    placeholder="Start typing a name...",
)
with st.expander("Set levels for the opponent's Pokemon (default is "
                 + str(DEFAULT_LEVEL) + ")"):
    opponent_levels = level_editor(opponent_pokemon, "opponent_levels")

with st.expander("Save or load your lists"):
    st.download_button(
        "Download my lists",
        make_save_text(my_pokemon, opponent_pokemon,
                       my_levels, opponent_levels),
        file_name="pokemon_helper_save.json",
        mime="application/json",
    )
    st.file_uploader("Load a saved file", type="json", key="save_file",
                     on_change=load_saved_file)
    if st.session_state.get("load_ok") is False:
        st.warning("Couldn't read that file. Use one downloaded from this app.")

team_size = st.slider("Team size", 1, 6, 6)

with st.expander("Advanced scoring"):
    backup_weight = st.slider(
        "Backup answers: how much each extra good answer counts, as a "
        "fraction of the one before it", 0.0, 1.0, 0.2, 0.05)
    strength_weight = st.slider(
        "Strength and level: how much being stronger or weaker than the "
        "opponent matters", 0.0, 2.0, 1.0, 0.05)
    speed_weight = st.slider(
        "Speed: how much moving first matters", 0.0, 1.0, 0.25, 0.05)

if st.button("Build my team"):
    if len(my_pokemon) == 0 or len(opponent_pokemon) == 0:
        st.error("Pick at least one Pokemon on each side.")
    else:
        with st.spinner("Looking up Pokemon..."):
            inventory, missing_mine = load_pokemon_list(
                my_pokemon, my_levels)
            opponents, missing_theirs = load_pokemon_list(
                opponent_pokemon, opponent_levels)

        for name in missing_mine + missing_theirs:
            st.warning("Couldn't load: " + pretty_name(name))

        if len(inventory) == 0 or len(opponents) == 0:
            st.error("Couldn't load enough Pokemon. Try again in a moment.")
        else:
            team = pick_team(inventory, opponents, team_size,
                             backup_weight, strength_weight, speed_weight)
            st.subheader("Your suggested team")
            show_pokemon_row(team)
            st.subheader("Opponent's team")
            show_pokemon_row(opponents)

            st.subheader("Why these picks?")
            st.caption("Team score: " + str(team_score(
                team, opponents, backup_weight, strength_weight,
                speed_weight)))
            st.caption("Each cell shows the best multiplier your Pokemon's "
                       "types get against that opponent, and the worst "
                       "multiplier the opponent's types get against yours.")
            st.dataframe(build_matchup_table(team, opponents),
                         hide_index=True)

            st.subheader("Safe answers")
            st.caption("Teammates that hit the opponent for 2x or more "
                       "without taking more than 1x back.")
            for opponent in opponents:
                answers = safe_answers(team, opponent)
                if answers:
                    shown = []
                    for answer in answers:
                        shown.append(pretty_name(answer))
                    st.write("**" + pretty_name(opponent["name"]) + ":** "
                             + ", ".join(shown))
                else:
                    st.write("**" + pretty_name(opponent["name"])
                             + ":** no safe answer on this team")