from pathlib import Path

import pandas as pd
import streamlit as st

from loader import prepare
from pricer import MIN_GAMES, estimate

DATA = Path(__file__).parent / "data" / "games_weather_clean.csv"
NOT_IN_FILE = "(not in my file)"
NEEDED = {"date": "Game date", "park_name": "Park or venue", "attendance": "Attendance"}
EXTRA = {"day_night": "Day or night", "tmax_f": "Daily high temperature (°F)", "season": "Season"}


@st.cache_data
def load_games():
    return pd.read_csv(DATA)


st.title("Date pricer")

uploaded = st.file_uploader(
    "Use your own game log (CSV). Leave this empty to use the built-in MLB games, 2008 to 2024.",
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
        st.error(
            f"The tool cannot run until you choose a column for: {', '.join(unchosen)}. "
            "If your file has no such column, it cannot be used."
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

if n == 0:
    st.warning("No games in the data at this park in this month, so there is no estimate.")
elif not result["enough"]:
    st.warning(
        f"Only {n} games at this park in this month (fewer than {MIN_GAMES}). "
        f"Their average index is {result['index']:.3f}, but that is too few games to rely on. "
        "This average uses every game at this park in this month, "
        "whatever the weekday or time of day you chose."
    )
    st.dataframe(result["games"])
else:
    st.write(f"Expected attendance index: {result['index']:.3f}, based on {n} comparable games.")
    st.write(f"Step {result['step']} of 6. Matched on: {result['label']}.")
    st.dataframe(result["games"])