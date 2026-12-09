# MLB Date Pricer

FA550 capstone (Interactive Tool track), Daniel Rochell, Fall 2026. Work in progress.

A one-screen tool for someone buying sponsorship on a specific game date. Pick a park, month, weekday, day or night, and temperature band, and it shows the expected attendance index from comparable past games, with the number of games behind it.

The attendance index is a game's attendance divided by that park's average attendance that season. 1.00 is a normal crowd for that park; 0.94 is six percent below normal.

## How to run it

1. Install uv: https://docs.astral.sh/uv/getting-started/installation/
2. On this repository's GitHub page, click the green **Code** button, then **Download ZIP**. Unzip it.
3. Open a terminal in the unzipped folder (the one that contains `app.py`).
4. Run:

       uv run streamlit run app.py

The first run downloads the required packages (35), then opens the tool in your browser. To stop the tool, press Ctrl+C in the terminal.

## How to read the result

The tool looks for past games that match your choices and needs at least 30 of them. If fewer than 30 match all five choices, it relaxes one choice at a time, in this order, and stops at the first step with 30 games:

1. Park, month, exact weekday, day or night, temperature
2. Park, month, exact weekday, day or night
3. Park, month, exact weekday
4. Park, month, Friday to Sunday or Monday to Thursday, day or night
5. Park, month, Friday to Sunday or Monday to Thursday
6. Park and month only

The page says which step it used ("Step 4 of 6") and how many games are behind the number. If even park and month has fewer than 30 games, it shows the average with a warning. The park is never relaxed.

## Does it beat a simple average?

`heldout_test.py` hides the 2024 season, predicts each 2024 game from 2008 to 2023 games only, and compares the tool with the plain park-month average. To run it:

       uv run python heldout_test.py

Result on 9 December 2026, all parks, 2,390 games: the tool's average miss was 15.7 index points and the park-month average's was 19.0, an improvement of 3.3 points. The pass mark, set before the test was run, was 0.7 points. Every game's prediction is in `heldout_2024_results.csv`.

## Use your own game log

Upload a CSV file in the box at the top of the page. The tool then asks which of your columns is which.

Your file must have:

- a game date
- a park or venue name
- attendance

Your file may also have:

- day or night
- the daily high temperature in °F
- a season label, if your league's season runs across two calendar years

From these the tool works out the month, the weekday and the attendance index. If your file has no season column, each game's season is the year in its date. If it has no day or night or no temperature, the tool still runs, says that estimates ignore that input, and switches that choice off. If a required column is missing, the tool stops and says which one.

Three small test files are in `test_files`. To check the loader against them:

       uv run python test_loader.py

## Status (9 December 2026)

Working: loads 34,877 games (2008 to 2024, 30 parks); five inputs; the six-step rule above; the held-out 2024 test; loading another analyst's game log.

Not done yet: a test by an outside person on a game log I did not clean, and the full documentation of limitations.

## Data

Game logs from Retrosheet, joined to daily weather from NOAA GHCN-Daily. The cleaned file is `data/games_weather_clean.csv`. Temperature is the daily high at the city's airport, not the temperature at game time.

The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".