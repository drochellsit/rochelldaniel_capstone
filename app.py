from pathlib import Path

import pandas as pd
import streamlit as st

from pricer import MIN_GAMES, estimate

DATA = Path(__file__).parent / "data" / "games_weather_clean.csv"


@st.cache_data
def load_games():
    return pd.read_csv(DATA)


games = load_games()

st.title("Date pricer")
st.write(f"{len(games):,} games loaded, {games.shape[1]} columns")

park = st.selectbox("Park", sorted(games["park_name"].unique()))
month = st.selectbox("Month", sorted(games["month"].unique()))
weekday = st.selectbox("Weekday", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
day_night = st.selectbox("Day or night (D / N)", sorted(games["day_night"].dropna().unique()))
temp_band = st.selectbox("Temperature band (daily high, °F)", sorted(games["temp_band"].dropna().unique()))

result = estimate(games, park, month, weekday, day_night, temp_band)
n = result["n"]

if n == 0:
    st.warning("No games in the data at this park in this month, so there is no estimate.")
elif not result["enough"]:
    st.warning(
        f"Only {n} games at this park in this month (fewer than {MIN_GAMES}). "
        f"Their average index is {result['index']:.3f}, but that is too few games to rely on."
    )
    st.dataframe(result["games"])
else:
    st.write(f"Expected attendance index: {result['index']:.3f}, based on {n} comparable games.")
    st.write(f"Step {result['step']} of 6. Matched on: {result['label']}.")
    st.dataframe(result["games"])