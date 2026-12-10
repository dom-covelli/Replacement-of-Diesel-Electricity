import os
import re
import pandas as pd

folder = "/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/output_data/L_s_H_d"

# Regex to extract latitude and longitude
pattern = re.compile(r"lat_([+-]?\d+)_lon_([+-]?\d+)")

existing = set()

# =========================================
# SCAN EXISTING FILES
# =========================================
for fname in os.listdir(folder):
    match = pattern.search(fname)
    if match:
        lat = int(match.group(1))
        lon = int(match.group(2))
        existing.add((lat, lon))

print("Locations found:", len(existing))

# =========================================
# GENERATE 5° GRID
# =========================================
expected = set()

latitudes = list(range(-90, 91, 5))          # -90 to 90 every 5°
longitudes = list(range(-180, 180, 5))      # -180 to 175 every 5°

for lat in latitudes:
    if lat in (-90, 90):
        expected.add((lat, 0))  # poles only need one location
    else:
        for lon in longitudes:
            expected.add((lat, lon))

print("Expected locations:", len(expected))

# =========================================
# FIND MISSING
# =========================================
missing = expected - existing

print("Missing locations:", len(missing))

# =========================================
# SAVE TO CSV
# =========================================
missing_df = pd.DataFrame(list(missing), columns=["latitude", "longitude"])
missing_df = missing_df.sort_values(["latitude", "longitude"])

output_path = "/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/missing_locations_no_wind_L_s_H_d.csv"
missing_df.to_csv(output_path, index=False)

print("Missing locations saved to:", output_path)