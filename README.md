\# MLB Date Pricer



FA550 capstone (Interactive Tool track), Daniel Rochell, Fall 2026. Work in progress.



A one-screen tool for someone buying sponsorship on a specific game date. Pick a park, month, weekday, day or night, and temperature band, and it shows the expected attendance index from comparable past games, with the number of games behind it.



The attendance index is a game's attendance divided by that park's average attendance that season. 1.00 is a normal crowd for that park; 0.94 is six percent below normal.



\## How to run it



1\. Install uv: https://docs.astral.sh/uv/getting-started/installation/

2\. Download this repository and open a terminal in its folder.

3\. Run:



&#x20;      uv run streamlit run app.py



The first run downloads the required packages (35), then opens the tool in your browser.



\## Status (2 December 2026)



Working: loads 34,877 games (2008–2024, 30 parks); five inputs; expected index with the game count; a warning when fewer than 10 games match.



Not built yet: the pooling rule for small groups, the held-out 2024 test, the loader for another analyst's game log, and the full documentation.



\## Data



Game logs from Retrosheet, joined to daily weather from NOAA GHCN-Daily. The cleaned file is `data/games\_weather\_clean.csv`.



The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

