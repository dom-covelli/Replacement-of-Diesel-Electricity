import os
import re
import pandas as pd

folder = "/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/output_data/all_M_wsb_M_d"

# Regex to extract latitude and longitude
pattern = re.compile(r"lat_([+-]?\d+)_lon_([+-]?\d+)")

existing = set()

# Scan all files
for fname in os.listdir(folder):
    match = pattern.search(fname)
    if match:
        lat = int(match.group(1))
        lon = int(match.group(2))
        existing.add((lat, lon))

print("Locations found:", len(existing))

# Generate expected grid
expected = set()

for lat in range(-90, 91):

    if lat in (-90, 90):
        expected.add((lat, 0))  # poles only need one location
    else:
        for lon in range(-180, 180):
            expected.add((lat, lon))

print("Expected locations:", len(expected))

missing = expected - existing

print("Missing locations:", len(missing))

# Save missing locations
missing_df = pd.DataFrame(list(missing), columns=["latitude", "longitude"])
missing_df = missing_df.sort_values(["latitude", "longitude"])

output_path = "/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/missing_locations_all_M_wsb_M_d.csv"
missing_df.to_csv(output_path, index=False)

print("Missing locations saved to:", output_path)