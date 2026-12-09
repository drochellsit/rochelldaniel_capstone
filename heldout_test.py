from pathlib import Path

import pandas as pd

from pricer import estimate

HERE = Path(__file__).parent
PASS_MARGIN = 0.007

games = pd.read_csv(HERE / "data" / "games_weather_clean.csv")
past = games[games["season"] < 2024]
test = games[games["season"] == 2024]

rows = []
for game in test.itertuples():
    result = estimate(past, game.park_name, game.month, game.day_of_week, game.day_night, game.temp_band)
    if result["n"] == 0:
        continue
    park_month = past[(past["park_name"] == game.park_name) & (past["month"] == game.month)]
    rows.append({
        "park": game.park_name, "date": game.date, "actual": game.att_index,
        "tool": result["index"], "baseline": park_month["att_index"].mean(), "step": result["step"],
    })

out = pd.DataFrame(rows)
out["tool_miss"] = (out["tool"] - out["actual"]).abs()
out["baseline_miss"] = (out["baseline"] - out["actual"]).abs()
out.to_csv(HERE / "heldout_2024_results.csv", index=False)


def report(name, df):
    tool = df["tool_miss"].mean()
    base = df["baseline_miss"].mean()
    print(f"{name}: {len(df)} games")
    print(f"  tool average miss:       {tool:.4f}")
    print(f"  park-month average miss: {base:.4f}")
    print(f"  improvement:             {base - tool:.4f} (pass mark {PASS_MARGIN})")
    return base - tool


print(f"2024 games: {len(test)}, scored: {len(out)}, skipped (no past games at that park and month): {len(test) - len(out)}")
gain = report("All parks", out)
report("Wrigley Field", out[out["park"] == "Wrigley Field"])
print("Games by step:")
print(out["step"].value_counts().sort_index().to_string())
print("RESULT:", "PASS" if gain >= PASS_MARGIN else "FAIL")