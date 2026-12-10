import os
import re
import pickle
import pandas as pd

# =========================================
# USER PATHS
# =========================================

base_input_directory = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/output_data"
output_directory = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/aggregated output data"

os.makedirs(output_directory, exist_ok=True)

# =========================================
# CASE SETTINGS (ONLY 3)
# =========================================

solar_costs = ["H", "M", "L"]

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
# EXPECTED GRID (same sparse grid)
# =========================================

all_lons = list(range(-180, 180, 5))   # -180 → 175
all_lats = list(range(90, -91, -5))    #  90 → -90

# =========================================
# PROCESS EACH CASE
# =========================================

for s_cost in solar_costs:

    case_folder_name = f"{s_cost}_sb"
    input_directory = os.path.join(base_input_directory, case_folder_name)

    output_csv = os.path.join(
        output_directory,
        f"system_cost_grid_{case_folder_name}.csv"
    )

    if not os.path.isdir(input_directory):
        print(f"Skipping {case_folder_name}: folder not found")
        continue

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
            print(f"Skipping {filename} in {case_folder_name}: {e}")

    df = pd.DataFrame(rows)

    if df.empty:
        print(f"Skipping {case_folder_name}: no pickle files were successfully read")
        continue

    # =========================================
    # CREATE GRID
    # =========================================

    grid = df.pivot(index="longitude", columns="latitude", values="system_cost")

    grid = grid.reindex(index=all_lons, columns=all_lats)

    # Ensure ordering
    grid = grid.sort_index(axis=0)
    grid = grid[all_lats]

    # =========================================
    # SAVE CSV
    # =========================================

    grid.to_csv(output_csv, index_label="longitude")

    print(f"Saved: {output_csv}   shape={grid.shape}")