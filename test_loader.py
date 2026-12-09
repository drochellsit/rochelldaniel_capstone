from pathlib import Path

import pandas as pd

from loader import prepare

HERE = Path(__file__).parent
FILES = HERE / "test_files"
FILES.mkdir(exist_ok=True)

full = pd.read_csv(HERE / "data" / "games_weather_clean.csv")
two_parks = sorted(full["park_name"].unique())[:2]
sample = full[(full["season"] >= 2022) & full["park_name"].isin(two_parks)]
base = sample[["date", "park_name", "attendance", "day_night", "tmax_f"]]

base.drop(columns="attendance").to_csv(FILES / "missing_attendance.csv", index=False)
base.drop(columns="tmax_f").to_csv(FILES / "missing_temperature.csv", index=False)
base.rename(columns={"date": "game_date", "park_name": "venue", "attendance": "crowd"}).to_csv(
    FILES / "renamed_columns.csv", index=False
)


def show(name, passed, detail):
    print(f"{'PASS' if passed else 'FAIL'}  {name}: {detail}")


try:
    prepare(pd.read_csv(FILES / "missing_attendance.csv"))
    show("1. Missing attendance must stop", False, "it did not stop")
except ValueError as error:
    show("1. Missing attendance must stop", "attendance" in str(error), str(error))

games, notes = prepare(pd.read_csv(FILES / "missing_temperature.csv"))
said_so = any("temperature" in note for note in notes)
show("2. Missing temperature must carry on and say so", said_so and (games["temp_band"] == "any").all(), "; ".join(notes))

renamed = pd.read_csv(FILES / "renamed_columns.csv")
try:
    prepare(renamed)
    show("3a. Renamed columns, no matching given, must stop", False, "it did not stop")
except ValueError as error:
    show("3a. Renamed columns, no matching given, must stop", True, str(error))
games, notes = prepare(renamed, {"date": "game_date", "park_name": "venue", "attendance": "crowd"})
show("3b. Renamed columns with matching must load every row", len(games) == len(renamed), f"{len(games)} of {len(renamed)} rows")

games, notes = prepare(full)
gap = (games["att_index"] - full["att_index"]).abs().max()
show("4. Loader's index must equal the index in my own file", gap < 0.0005, f"largest difference {gap:.6f}")