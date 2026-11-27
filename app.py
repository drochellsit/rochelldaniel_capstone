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
st.dataframe(games.head(20))