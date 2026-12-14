\# How the data was built



These files built `data/games\_weather\_clean.csv`, the cleaned file the tool uses. They come from my A3 assignment and are here so a reader can see, and repeat, every step.



| File | What it does |

|---|---|

| `01\_profile.ipynb` | First look at the raw game logs and weather files |

| `build\_bridge.py` | Builds the table that assigns each park to a weather station |

| `02\_pipeline.ipynb` | Reads the game logs, removes games, joins the weather, adds the index, and writes the cleaned file |

| `data\_dictionary.csv` | Every column in the cleaned file and what it means |

| `requirements.txt` | The Python packages the notebooks use |

| `reference/` | The park list, the park-to-station bridge, and Retrosheet's park codes |



\## The raw data is not included



The raw downloads are about 350 MB, so they are not in this repository. To rebuild the cleaned file you would need:



\- \*\*Retrosheet game logs\*\* for 2010 to 2025, one file per season (`GL2010.TXT` to `GL2025.TXT`), from the Game Logs page at retrosheet.org. The notebook expects them in `data/raw/gamelogs/`.

\- \*\*NOAA GHCN-Daily weather\*\*, one CSV file per weather station, named by station ID. The stations are listed in `reference/park\_bridge.csv`. The notebook expects them in `data/raw/weather/`.

\- \*\*NOAA's station lists\*\* (`ghcnd-stations.txt` and `ghcnd-inventory.txt`), which `build\_bridge.py` uses to find stations near each park. With the files in `reference/`, they go in `data/raw/reference/`.



\## One thing to know when reading the notebook



One paragraph of explanation in `02\_pipeline.ipynb` still gives older counts for the doubleheader rule (358 games, 36,035 rows). I added the 2021 rule later and did not update that paragraph. The printed output beneath it is correct: 318 doubleheader games removed, and 34,877 games remaining.



The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".

