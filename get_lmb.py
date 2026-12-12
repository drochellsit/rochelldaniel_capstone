import csv
import json
import urllib.request
from pathlib import Path

OUT = Path(__file__).parent / "outside_data"
OUT.mkdir(exist_ok=True)
URL = (
    "https://statsapi.mlb.com/api/v1/schedule?sportId=23&leagueId=125&gameType=R"
    "&startDate={y}-01-01&endDate={y}-12-31&hydrate=venue,gameInfo"
)
COLUMNS = [
    "gamePk", "officialDate", "dayNight", "status.detailedState", "teams.home.team.name",
    "teams.away.team.name", "venue.name", "gameInfo.attendance", "doubleHeader",
]


def dig(game, dotted):
    value = game
    for key in dotted.split("."):
        value = value.get(key) if isinstance(value, dict) else None
    return value


rows = []
for year in [2022, 2023, 2024, 2025]:
    request = urllib.request.Request(URL.format(y=year), headers={"User-Agent": "fa550-student-capstone"})
    with urllib.request.urlopen(request, timeout=120) as reply:
        data = json.load(reply)
    games = [game for day in data.get("dates", []) for game in day.get("games", [])]
    print(year, len(games), "games")
    rows += [[dig(game, column) for column in COLUMNS] for game in games]

with open(OUT / "lmb_2022_2025_raw.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(COLUMNS)
    writer.writerows(rows)
print("saved", len(rows), "rows to outside_data/lmb_2022_2025_raw.csv")