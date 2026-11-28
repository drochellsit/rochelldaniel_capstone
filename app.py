from pathlib import Path

import pandas as pd
import streamlit as st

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

picked = games[
    (games["park_name"] == park)
    & (games["month"] == month)
    & (games["day_of_week"] == weekday)
    & (games["day_night"] == day_night)
    & (games["temp_band"] == temp_band)
]

st.write(f"{len(picked):,} comparable games. Average index: {picked['att_index'].mean():.3f}")
st.dataframe(picked)