import os
import re
import pickle
import pandas as pd

# =========================================
# USER PATHS
# =========================================

input_directory = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/output_data/noCoC_L_wsb_M_d"
output_directory = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/aggregated output data"

os.makedirs(output_directory, exist_ok=True)

output_csv = os.path.join(output_directory, "system_cost_grid_noCoC_L_wsb_M_d.csv")

# =========================================
# LAT/LON PARSER
# =========================================

lat_pattern = re.compile(r"lat_([+-]?\d+)")
lon_pattern = re.compile(r"lon_([+-]?\d+)")

def extract_lat_lon(filename):
    lat = int(lat_pattern.search(filename).group(1))
    lon = int(lon_pattern.search(filename).group(1))
    return lat, lon

# =========================================
# READ PICKLES
# =========================================

rows = []

for filename in os.listdir(input_directory):

    if not filename.endswith(".pickle"):
        continue

    filepath = os.path.join(input_directory, filename)

    try:
        lat, lon = extract_lat_lon(filename)

        with open(filepath, "rb") as f:
            data = pickle.load(f)

        system_cost = data["case results"]["system cost [$/h]"].values[0]

        rows.append({
            "latitude": lat,
            "longitude": lon,
            "system_cost": system_cost
        })

    except Exception as e:
        print(f"Skipping {filename}: {e}")

# =========================================
# BUILD DATAFRAME
# =========================================

df = pd.DataFrame(rows)

if df.empty:
    raise RuntimeError("No pickle files were successfully read.")

# =========================================
# CREATE GRID
# rows    = longitude
# columns = latitude
# =========================================

grid = df.pivot(index="longitude", columns="latitude", values="system_cost")

# Full expected coordinate ranges
all_lons = list(range(-180, 180))       # -180 → 179
all_lats = list(range(90, -91, -1))     # 90 → -90

grid = grid.reindex(index=all_lons, columns=all_lats)

# Ensure ordering
grid = grid.sort_index(axis=0)   # longitude ascending
grid = grid[all_lats]            # latitude descending

# =========================================
# SAVE CSV
# =========================================

grid.to_csv(output_csv, index_label="longitude")

print("System cost grid saved to:")
print(output_csv)
print(f"Grid shape: {grid.shape}")