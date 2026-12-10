#!/bin/bash
#SBATCH --job-name=low_wind_days
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=08:00:00
#SBATCH --output=/resnick/groups/lewisgroup/Dominic\ Diesel/Optimized\ Systems/slurm_low_wind_days_%j.out
#SBATCH --error=/resnick/groups/lewisgroup/Dominic\ Diesel/Optimized\ Systems/slurm_low_wind_days_%j.err

set -euo pipefail

echo "===== JOB START ====="
date
hostname
pwd

# If needed, uncomment one of these depending on your setup
# module load python
# source ~/.bashrc
# conda activate base

python <<'PYCODE'
import os
import re
import pandas as pd
import numpy as np

# =====================================================
# USER SETTINGS
# =====================================================

input_folder = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/clab_pypsa/ERA_5_Capacity_Factors/All_CFs_new_correct_index"
output_csv = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/low_wind_days_grid_correct_index.csv"

file_prefix = "wcf_"
threshold_fraction = 0.50   # low-wind day = daily mean <= 50% of that location's mean CF
verbose = True
print_every = 50
save_every = 500   # save checkpoint every N newly processed files

# =====================================================
# LAT/LON PARSER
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
# =====================================================

def read_cf_file(filepath):
    """
    Finds the line beginning with:
        year,month,day,hour,cfs
    then reads the CSV from there onward.
    Returns a dataframe with year, month, day, hour, cfs.
    Filters to only 2015-01-01 through 2019-12-31.
    """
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
    df.columns = [str(c).strip().lower() for c in df.columns]

    for col in expected_cols:
        if col not in df.columns:
            raise ValueError(f"'{col}' column not found in file: {filepath}")

    df = df[expected_cols].copy()

    for col in expected_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["year", "month", "day", "hour", "cfs"]).copy()

    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].astype(int)
    df["day"] = df["day"].astype(int)
    df["hour"] = df["hour"].astype(int)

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
    df = df[(df["date"] >= start_date) & (df["date"] <= end_date)].copy()

    return df

# =====================================================
# METRIC CALCULATION
# =====================================================

def compute_low_wind_days(filepath, threshold_fraction=0.50):
    """
    A low-wind day is defined as a day whose daily mean wind CF
    is <= threshold_fraction * overall mean wind CF at that location.
    """
    df = read_cf_file(filepath)

    if df.empty:
        return np.nan, np.nan, np.nan

    overall_mean = df["cfs"].mean()

    if pd.isna(overall_mean):
        return np.nan, np.nan, np.nan

    daily_means = df.groupby("date")["cfs"].mean()
    n_days = len(daily_means)

    if overall_mean <= 0:
        return 0, overall_mean, n_days

    low_days = int((daily_means <= threshold_fraction * overall_mean).sum())

    return low_days, overall_mean, n_days

# =====================================================
# LOAD EXISTING OUTPUT IF PRESENT
# =====================================================

if os.path.exists(output_csv):
    if verbose:
        print(f"Existing output found, loading checkpoint: {output_csv}")
    existing_grid = pd.read_csv(output_csv, index_col=0)
    existing_grid.index = pd.to_numeric(existing_grid.index, errors="coerce")
    existing_grid.columns = pd.to_numeric(existing_grid.columns, errors="coerce")
else:
    existing_grid = pd.DataFrame(
        index=np.arange(-180, 180, 1),
        columns=np.arange(90, -91, -1),
        dtype=float
    )

# =====================================================
# GET FILE LIST
# =====================================================

all_files = sorted(
    f for f in os.listdir(input_folder)
    if f.lower().startswith(file_prefix.lower()) and f.lower().endswith(".csv")
)

if verbose:
    print(f"Found {len(all_files)} candidate wind CF files.")

processed_new = 0
attempted = 0

# =====================================================
# MAIN LOOP
# =====================================================

for fname in all_files:
    attempted += 1

    try:
        lat, lon = extract_lat_lon(fname)
    except Exception as e:
        print(f"Skipping {fname}: {e}")
        continue

    # Skip if already calculated
    if lon in existing_grid.index and lat in existing_grid.columns:
        current_val = existing_grid.loc[lon, lat]
        if pd.notna(current_val):
            continue

    filepath = os.path.join(input_folder, fname)

    try:
        low_days, mean_cf, n_days = compute_low_wind_days(
            filepath,
            threshold_fraction=threshold_fraction
        )
        existing_grid.loc[lon, lat] = low_days
        processed_new += 1

    except Exception as e:
        print(f"Error processing {fname}: {e}")
        continue

    if verbose and processed_new % print_every == 0:
        print(f"Newly processed {processed_new} files...")

    if processed_new > 0 and processed_new % save_every == 0:
        existing_grid.to_csv(output_csv)
        if verbose:
            print(f"Checkpoint saved after {processed_new} new files -> {output_csv}")

# =====================================================
# FINAL SAVE
# =====================================================

existing_grid = existing_grid.reindex(index=np.arange(-180, 180, 1))
existing_grid = existing_grid.reindex(columns=np.arange(90, -91, -1))

existing_grid.to_csv(output_csv)

print("\nDone.")
print(f"Attempted files: {attempted}")
print(f"Newly processed files this run: {processed_new}")
print(f"Saved output to:\n{output_csv}")
PYCODE

echo "===== JOB END ====="
date