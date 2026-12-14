from pathlib import Path

import pandas as pd
import streamlit as st

from loader import prepare
from pricer import MIN_GAMES, estimate

DATA = Path(__file__).parent / "data" / "games_weather_clean.csv"
NOT_IN_FILE = "(not in my file)"
NEEDED = {"date": "Game date", "park_name": "Park or venue", "attendance": "Attendance"}
EXTRA = {"day_night": "Day or night", "tmax_f": "Daily high temperature (°F)", "season": "Season"}
KEY_COLUMNS = ["date", "day_of_week", "day_night", "visitor", "attendance", "tmax_f", "att_index"]
DROPPED = {
    1: [],
    2: ["temperature"],
    3: ["day or night", "temperature"],
    4: ["exact weekday", "temperature"],
    5: ["exact weekday", "day or night", "temperature"],
    6: ["weekday", "day or night", "temperature"],
}


@st.cache_data
def load_games():
    return pd.read_csv(DATA)


def show_games(table):
    if st.checkbox("Show all columns"):
        st.dataframe(table)
    else:
        st.dataframe(table[[column for column in KEY_COLUMNS if column in table.columns]])


st.title("Date pricer")

uploaded = st.file_uploader(
    "Use your own game log (CSV). Leave this empty to use the built-in MLB games, 2010 to 2025.",
    type=["csv"],
)

if uploaded is None:
    games = load_games()
else:
    raw = pd.read_csv(uploaded)
    columns = list(raw.columns)
    st.subheader("Your file's columns")
    st.write("Tell the tool which of your columns is which.")
    names = {}
    for ours, label in NEEDED.items():
        guess = columns.index(ours) if ours in columns else None
        names[ours] = st.selectbox(f"{label} (required)", columns, index=guess)
    for ours, label in EXTRA.items():
        choices = [NOT_IN_FILE] + columns
        guess = choices.index(ours) if ours in columns else 0
        picked = st.selectbox(f"{label} (optional)", choices, index=guess)
        names[ours] = None if picked == NOT_IN_FILE else picked

    unchosen = [label for ours, label in NEEDED.items() if names[ours] is None]
    if unchosen:
        st.info(
            f"Your file is loaded. To continue, choose a column above for: {', '.join(unchosen)}. "
            "If your file has no such column, the tool cannot use it."
        )
        st.stop()
    try:
        games, notes = prepare(raw, names)
    except ValueError as problem:
        st.error(str(problem))
        st.stop()
    for note in notes:
        st.info(note)

st.subheader("The date to price")
st.write(f"{len(games):,} games loaded, {games['park_name'].nunique()} parks")

park = st.selectbox("Park", sorted(games["park_name"].unique()))
month = st.selectbox("Month", sorted(games["month"].unique()))
weekday = st.selectbox("Weekday", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
times = sorted(games["day_night"].dropna().unique())
day_night = st.selectbox("Day or night", times, disabled=times == ["any"])
bands = sorted(games["temp_band"].dropna().unique())
temp_band = st.selectbox("Temperature band (daily high, °F)", bands, disabled=bands == ["any"])

result = estimate(games, park, month, weekday, day_night, temp_band)
n = result["n"]
games_word = "game" if n == 1 else "games"

if n == 0:
    st.warning("No games in the data at this park in this month, so there is no estimate.")
elif not result["enough"]:
    st.warning(
        f"Only {n} {games_word} at this park in this month (fewer than {MIN_GAMES}). "
        f"The average index is {result['index']:.3f}, but that is too few games to rely on. "
        "This average uses every game at this park in this month, "
        "whatever the weekday or time of day you chose."
    )
    show_games(result["games"])
else:
    low = result["games"]["att_index"].quantile(0.1)
    high = result["games"]["att_index"].quantile(0.9)
    not_used = [
        item for item in DROPPED[result["step"]]
        if not (item == "temperature" and bands == ["any"])
        and not (item == "day or night" and times == ["any"])
    ]
    st.write(f"Expected attendance index: {result['index']:.3f}, based on {n} comparable games.")
    st.write(f"8 in 10 of those games fell between {low:.2f} and {high:.2f}.")
    st.write(f"Step {result['step']} of 6. Matched on: {result['label']}.")
    if not_used:
        st.write(f"Not used for this estimate: {', '.join(not_used)}.")
    show_games(result["games"])