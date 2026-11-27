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
picked = games[games["park_name"] == park]
st.write(f"{len(picked):,} games at {park}. Average index: {picked['att_index'].mean():.3f}")
st.dataframe(picked.head(20))