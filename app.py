import streamlit as st

from team_picker import load_pokemon_list, pick_team

st.set_page_config(page_title="Pokemon Team Helper", page_icon="⚔️")


def split_names(text):
    # Allow names separated by commas OR by new lines
    return text.replace("\n", ",").split(",")


def show_pokemon_row(pokemon_list):
    columns = st.columns(len(pokemon_list))
    for column, pokemon in zip(columns, pokemon_list):
        with column:
            if pokemon["sprite"]:
                st.image(pokemon["sprite"], width=96)
            st.write(pokemon["name"].title())
            st.caption(" / ".join(pokemon["types"]))


st.title("Pokemon Team Helper")
st.write("Enter your Pokemon and your opponent's team, and get the best "
         "team from your collection based on type matchups.")

inventory_text = st.text_area(
    "Your Pokemon (one per line, or separated by commas)", height=150)
opponent_text = st.text_area("Opponent's team", height=100)

team_size = st.slider("Team size", 1, 6, 6)

if st.button("Build my team"):
    inventory, missing_mine = load_pokemon_list(split_names(inventory_text))
    opponents, missing_theirs = load_pokemon_list(split_names(opponent_text))

    for name in missing_mine + missing_theirs:
        st.warning("Couldn't find: " + name)

    if len(inventory) == 0 or len(opponents) == 0:
        st.error("Enter at least one Pokemon on each side.")
    else:
        team = pick_team(inventory, opponents, team_size)
        st.subheader("Your suggested team")
        show_pokemon_row(team)
        st.subheader("Opponent's team")
        show_pokemon_row(opponents)