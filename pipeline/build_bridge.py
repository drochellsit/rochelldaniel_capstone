"""
Author: Daniel Rochell (FA550 A3)
build_bridge.py  --  the join key between ballparks and NOAA weather stations.

What it does
1. Reads park_list.csv (one row per ballpark: park_id, coordinates, roof type).
2. Loads NOAA's station list (ghcnd-stations.txt) and inventory (ghcnd-inventory.txt)
   from data/raw/reference/. If a file is missing it is downloaded once and saved
   there, so later runs work offline.
3. Keeps only stations that recorded TMAX, TMIN and PRCP for the whole study period.
4. For each park, finds the nearest such station, preferring a major station
   (ID starting USW, usually an airport) when one is within PREFER_USW_WITHIN_KM.
5. Writes park_bridge.csv (the key) and park_station_candidates.csv (the 3 closest
   options per park, for checking the picks by hand).

Run from the pipeline folder:  python build_bridge.py
Needs: pandas, numpy. Internet only on the first run if the NOAA files are absent.
"""
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd

REF = Path("data/raw/reference")
PARKS_IN = REF / "park_list.csv"
BRIDGE_OUT = REF / "park_bridge.csv"
CANDIDATES_OUT = REF / "park_station_candidates.csv"

START_YEAR, END_YEAR = 2010, 2025      # a station must cover all of it
PREFER_USW_WITHIN_KM = 30              # take a major (USW) station if one is this close
FLAG_OVER_KM = 25                      # flag picks farther than this for a manual look
NOAA = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/"


def fetch_if_missing(name):
    """Return the local path of a NOAA metadata file, downloading it once if absent."""
    path = REF / name
    if not path.exists():
        print(f"downloading {name} ...")
        urlretrieve(NOAA + name, path)
    return path


# ---- 1. Parks -------------------------------------------------------------
parks = pd.read_csv(PARKS_IN)
if parks["park_id"].isna().any():
    raise SystemExit("park_list.csv has blank park_id values: fill them from ballparks.csv first.")
if parks["park_id"].duplicated().any():
    raise SystemExit(f"duplicate park_id: {parks[parks['park_id'].duplicated()]['park_id'].tolist()}")

# ---- 2. NOAA station list and inventory (fixed-width text files) ----------
# Column positions come from the GHCN-Daily readme, sections "ghcnd-stations.txt"
# and "ghcnd-inventory.txt".
stations = pd.read_fwf(
    fetch_if_missing("ghcnd-stations.txt"),
    colspecs=[(0, 11), (12, 20), (21, 30), (41, 71)],
    names=["station_id", "st_lat", "st_lon", "station_name"],
)
inventory = pd.read_fwf(
    fetch_if_missing("ghcnd-inventory.txt"),
    colspecs=[(0, 11), (31, 35), (36, 40), (41, 45)],
    names=["station_id", "element", "first_year", "last_year"],
)

# ---- 3. Stations with complete coverage of all three variables -------------
need = {"TMAX", "TMIN", "PRCP"}
cov = inventory[
    inventory["element"].isin(need)
    & (inventory["first_year"] <= START_YEAR)
    & (inventory["last_year"] >= END_YEAR)
]
good_ids = cov.groupby("station_id")["element"].nunique()
good_ids = good_ids[good_ids == len(need)].index
good = stations[stations["station_id"].isin(good_ids)].reset_index(drop=True)
print(f"{len(good):,} stations have TMAX, TMIN and PRCP for {START_YEAR}-{END_YEAR}")


# ---- 4. Distance from each park to every good station (haversine, km) -----
def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km between two points given in decimal degrees."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * np.arcsin(np.sqrt(a))


chosen, candidates = [], []
for _, p in parks.iterrows():
    d = good.copy()
    d["distance_km"] = haversine_km(p["latitude"], p["longitude"], d["st_lat"], d["st_lon"])
    d = d.sort_values("distance_km")

    top3 = d.head(3).assign(park_id=p["park_id"], park_name=p["park_name"])
    candidates.append(top3[["park_id", "park_name", "station_id", "station_name", "distance_km"]])

    usw = d[d["station_id"].str.startswith("USW") & (d["distance_km"] <= PREFER_USW_WITHIN_KM)]
    best = usw.iloc[0] if len(usw) else d.iloc[0]
    chosen.append({
        "station_id": best["station_id"],
        "station_name": best["station_name"],
        "distance_km": round(best["distance_km"], 1),
    })

bridge = pd.concat([parks.reset_index(drop=True), pd.DataFrame(chosen)], axis=1)
bridge["check_by_hand"] = bridge["distance_km"] > FLAG_OVER_KM

# ---- 4b. Manual overrides ---------------------------------------------------
# The nearest station is not always the most complete. Two picks had multi-season
# outages on game days (found at the integration step): Detroit City AP (2013-14)
# and Maryland Science Center (2021-22). Swap each for the next complete station.
OVERRIDES = {
    "DET05": "USW00094847",   # Detroit Metro AP
    "BAL12": "USW00093721",   # Baltimore-Washington Intl AP
}
for park, station in OVERRIDES.items():
    row = good[good["station_id"] == station].iloc[0]
    p = parks.loc[parks["park_id"] == park].iloc[0]
    bridge.loc[bridge["park_id"] == park, ["station_id", "station_name", "distance_km"]] = [
        station, row["station_name"],
        round(float(haversine_km(p["latitude"], p["longitude"], row["st_lat"], row["st_lon"])), 1),
    ]
bridge["check_by_hand"] = bridge["distance_km"] > FLAG_OVER_KM
   

# ---- 5. Save ---------------------------------------------------------------
bridge.to_csv(BRIDGE_OUT, index=False)
pd.concat(candidates).round({"distance_km": 1}).to_csv(CANDIDATES_OUT, index=False)

print(bridge[["park_id", "team", "park_name", "roof", "station_id", "station_name",
              "distance_km", "check_by_hand"]].to_string(index=False))
print(f"\n{bridge['check_by_hand'].sum()} parks flagged for a manual look (> {FLAG_OVER_KM} km)")
