import pandas as pd

REQUIRED = {"date": "date", "park_name": "park", "attendance": "attendance"}
OPTIONAL = ["day_night", "tmax_f", "season"]


def prepare(raw, names=None):
    names = names or {}
    games = pd.DataFrame()
    for col in list(REQUIRED) + OPTIONAL:
        theirs = names.get(col, col)
        if theirs in raw.columns:
            games[col] = raw[theirs]
        elif col in REQUIRED:
            raise ValueError(
                f"The file has no {REQUIRED[col]} column, and the tool cannot work without one. "
                f"Columns found in the file: {', '.join(raw.columns)}."
            )

    notes = []
    rows_before = len(games)
    games["date"] = pd.to_datetime(games["date"], errors="coerce")
    games["attendance"] = pd.to_numeric(games["attendance"], errors="coerce")
    games = games[games["date"].notna() & games["park_name"].notna() & (games["attendance"] > 0)].copy()
    if len(games) == 0:
        raise ValueError("No usable rows: every row is missing a date, a park, or an attendance above zero.")
    if len(games) < rows_before:
        notes.append(f"{rows_before - len(games)} rows were left out because the date, park or attendance was missing or zero.")

    if "season" not in games:
        games["season"] = games["date"].dt.year
        notes.append("No season column, so each game's season is the year in its date.")
    games["month"] = games["date"].dt.month
    games["day_of_week"] = games["date"].dt.day_name().str[:3]
    park_season_mean = games.groupby(["park_name", "season"])["attendance"].transform("mean")
    games["att_index"] = games["attendance"] / park_season_mean

    if "day_night" not in games:
        games["day_night"] = "any"
        notes.append("No day or night column, so estimates ignore day or night.")
    if "tmax_f" in games:
        highs = pd.to_numeric(games["tmax_f"], errors="coerce")
        bands = pd.cut(highs, [-200, 60, 70, 80, 200], right=False, labels=["<60", "60-69", "70-79", "80+"])
        games["temp_band"] = bands.astype("object")
    else:
        games["temp_band"] = "any"
        notes.append("No temperature column, so estimates ignore temperature.")

    games["date"] = games["date"].dt.strftime("%Y-%m-%d")
    return games, notes