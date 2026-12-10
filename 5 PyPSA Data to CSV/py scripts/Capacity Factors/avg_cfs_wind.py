
import os
import re
import pandas as pd
import numpy as np

# =====================================================
# USER SETTINGS
# =====================================================
# Below is the path to the correctly indexed files!!
input_folder = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/clab_pypsa/ERA_5_Capacity_Factors/CSV_Wind_CFs_New_Indexing"

# Choose one:
# file_prefix = "scf_"   # solar
file_prefix = "wcf_"     # wind

output_csv = rf"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/clab_pypsa/ERA_5_Capacity_Factors/average_{file_prefix[:-1]}_grid_5yr.csv"

verbose = True
print_every = 50
save_every = 500   # save checkpoint every N newly processed files

# =====================================================
# LAT/LON FILENAME PARSER
# Matches:
#   scf_lat+00_lon+000.csv
#   wcf_lat-89_lon-170.csv
# =====================================================

coord_pattern = re.compile(r"lat([+-]\d+)_lon([+-]\d+)", re.IGNORECASE)

def extract_lat_lon(filename):
    match = coord_pattern.search(filename)

    if match is None:
        raise ValueError(f"Could not parse lat/lon from filename: {filename}")

    lat = int(match.group(1))
    lon = int(match.group(2))

    return lat, lon

# =====================================================
# READ ONE CF FILE
# Finds the real header row:
# year,month,day,hour,cfs
#
# Keeps only 2015-01-01 through 2019-12-31
# and computes the mean CF over that period.
# =====================================================

def read_cf_file(filepath):
    header_idx = None

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for i, line in enumerate(f):
            if line.strip().lower().startswith("year,month,day,hour,cfs"):
                header_idx = i
                break

    if header_idx is None:
        raise ValueError(f"Could not find header row in file: {filepath}")

    df = pd.read_csv(filepath, skiprows=header_idx)

    expected_cols = ["year", "month", "day", "hour", "cfs"]

    # Normalize column names
    df.columns = [str(c).strip().lower() for c in df.columns]

    for col in expected_cols:
        if col not in df.columns:
            raise ValueError(f"'{col}' column not found in file: {filepath}")

    df = df[expected_cols].copy()

    # Convert all required columns to numeric
    for col in expected_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove invalid rows
    df = df.dropna(subset=expected_cols).copy()

    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].astype(int)
    df["day"] = df["day"].astype(int)
    df["hour"] = df["hour"].astype(int)

    # Build date column
    df["date"] = pd.to_datetime(
        {
            "year": df["year"],
            "month": df["month"],
            "day": df["day"]
        },
        errors="coerce"
    )

    df = df.dropna(subset=["date"]).copy()

    # Keep only 2015-01-01 through 2019-12-31
    start_date = pd.Timestamp("2015-01-01")
    end_date = pd.Timestamp("2019-12-31")

    df = df[
        (df["date"] >= start_date) &
        (df["date"] <= end_date)
    ].copy()

    if df.empty:
        raise ValueError(f"No valid 2015-2019 data found in file: {filepath}")

    # Mean capacity factor over 2015-2019
    return df["cfs"].mean()

# =====================================================
# BUILD OR LOAD GRID
# rows = longitude  -180 to 179
# cols = latitude    90 to -90
# No np.roll applied
# =====================================================

all_lats = list(range(90, -91, -1))
all_lons = list(range(-180, 180))

if os.path.exists(output_csv):
    print(f"Existing output found. Loading checkpoint: {output_csv}")

    grid = pd.read_csv(output_csv, index_col=0)

    # Convert labels back to numeric
    grid.index = pd.to_numeric(grid.index, errors="coerce")
    grid.columns = pd.to_numeric(grid.columns, errors="coerce")

    # Force expected grid ordering/shape
    grid = grid.reindex(
        index=all_lons,
        columns=all_lats
    )

else:
    print("No existing output found. Starting new grid.")

    grid = pd.DataFrame(
        np.nan,
        index=all_lons,
        columns=all_lats
    )

# =====================================================
# FIND ALREADY COMPLETED CELLS
# =====================================================

completed = set()

for lon in grid.index:
    for lat in grid.columns:

        if pd.notna(grid.loc[lon, lat]):
            completed.add((int(lat), int(lon)))

print(f"Already completed locations: {len(completed)}")

# =====================================================
# GET FILE LIST
# Only process the chosen technology
# =====================================================

all_files = sorted(
    f for f in os.listdir(input_folder)
    if f.lower().endswith(".csv")
    and f.lower().startswith(file_prefix.lower())
)

print(f"Total {file_prefix} files found: {len(all_files)}")
print(f"Output will be saved to: {output_csv}")

# =====================================================
# IDENTIFY FILES STILL MISSING
# =====================================================

files_to_process = []

for filename in all_files:

    try:
        lat, lon = extract_lat_lon(filename)

        if (lat, lon) not in completed:
            files_to_process.append(filename)

    except Exception as e:
        print(f"Skipping {filename}: {e}")

print(f"Files still to process: {len(files_to_process)}")

# =====================================================
# PROCESS ONLY UNFINISHED FILES
# =====================================================

n_processed = 0
n_skipped = 0

for filename in files_to_process:

    filepath = os.path.join(input_folder, filename)

    try:
        lat, lon = extract_lat_lon(filename)

        if lat not in grid.columns:
            raise ValueError(f"Latitude {lat} not in expected range")

        if lon not in grid.index:
            raise ValueError(f"Longitude {lon} not in expected range")

        mean_cf = read_cf_file(filepath)

        grid.loc[lon, lat] = mean_cf

        n_processed += 1

        if verbose and (n_processed % print_every == 0):
            print(
                f"Processed {n_processed}/"
                f"{len(files_to_process)} remaining files..."
            )

        if n_processed % save_every == 0:
            grid.to_csv(output_csv)
            print(
                f"Checkpoint saved after "
                f"{n_processed} newly processed files."
            )

    except Exception as e:
        n_skipped += 1
        print(f"Skipping {filename}: {e}")

# =====================================================
# FINAL SAVE
# =====================================================

grid = grid.reindex(
    index=all_lons,
    columns=all_lats
)

grid.to_csv(output_csv)

filled_count = int(grid.notna().sum().sum())
total_cells = grid.shape[0] * grid.shape[1]

print("\nDone.")
print(f"Newly processed files this run: {n_processed}")
print(f"Skipped this run:              {n_skipped}")
print(f"Total filled cells now:        {filled_count}/{total_cells}")
print(f"Output saved to:               {output_csv}")
print(f"Grid shape:                    {grid.shape}")

