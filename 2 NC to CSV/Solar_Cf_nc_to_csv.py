import os
import argparse
import time
from datetime import datetime, timedelta
import calendar
import csv

import netCDF4 as nc
import numpy as np


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def wgs84_to_index(lat_deg, lon_deg, lat_total=721, lon_total=1440):
    """
    Convert WGS84 degrees to ERA5 indices.
    FIXED: NetCDF latitude axis is +90 -> -90, so we flip the computed index.
    """
    lat_step = 180 / (lat_total - 1)
    lon_step = 360 / lon_total

    lat_deg = max(-90, min(90, lat_deg))
    lon_deg = ((lon_deg + 180) % 360) - 180  # wrap to [-180,180)

    # index assuming -90 -> +90
    lat_i = int(round((lat_deg + 90) / lat_step))
    lon_i = int(round((lon_deg + 180) / lon_step)) % lon_total

    lat_i = max(0, min(lat_total - 1, lat_i))
    lon_i = max(0, min(lon_total - 1, lon_i))

    # FIX: flip latitude for NetCDF ordering (+90..-90)
    lat_i = (lat_total - 1) - lat_i

    return lat_i, lon_i


def chunked(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i + n]


def lat_band_for_task(task_id: int, chunk_deg: int):
    start = -90 + task_id * chunk_deg
    end = min(start + chunk_deg - 1, 90)
    if start > 90:
        return []
    return list(range(start, end + 1))


def month_time_columns(year, month):
    """
    Return arrays year, month, day, hour for every hour in that month.
    Hour convention: 1..24 (matches your CSVs).
    """
    days_in_month = calendar.monthrange(year, month)[1]
    n_hours = days_in_month * 24

    years = np.full(n_hours, year, dtype=np.int16)
    months = np.full(n_hours, month, dtype=np.int8)

    # day repeats 24 times; hour cycles 1..24
    days = np.repeat(np.arange(1, days_in_month + 1, dtype=np.int8), 24)
    hours = np.tile(np.arange(1, 25, dtype=np.int8), days_in_month)

    return years, months, days, hours


def write_header(writer):
    # Matches your file structure/comments
    writer.writerow(["Solar cfs", "", "", "", ""])
    writer.writerow([])
    writer.writerow(["Lines above 'BEGIN_DATA' in the first column are for comment only.", "", "", "", ""])
    writer.writerow([])
    writer.writerow(["BEGIN_DATA"])
    writer.writerow(["year", "month", "day", "hour", "cfs"])


def main():
    parser = argparse.ArgumentParser(description="ERA5 Solar CF NetCDF -> per-location CSVs (lat-chunked, fast streaming).")
    parser.add_argument("--task-id", type=int, required=True)
    parser.add_argument("--chunk-deg", type=int, default=5)
    parser.add_argument("--lon-block-size", type=int, default=60)
    parser.add_argument("--threshold", type=float, default=1e-6)

    parser.add_argument("--nc-root", type=str, required=True)
    parser.add_argument("--out-root", type=str, required=True)

    parser.add_argument("--year-start", type=int, default=2010)
    parser.add_argument("--year-end", type=int, default=2019)

    args = parser.parse_args()

    lat_total = 721
    lon_total = 1440

    band_lats = lat_band_for_task(args.task_id, args.chunk_deg)
    if not band_lats:
        print(f"[{now_str()}] task_id={args.task_id}: no latitudes assigned. Exiting.")
        return

    lat_start, lat_end = band_lats[0], band_lats[-1]
    band_dir = os.path.join(args.out_root, f"lat_{lat_start:+03d}_to_{lat_end:+03d}")
    os.makedirs(band_dir, exist_ok=True)

    # Longitudes you want files for: -180..+179
    all_lons = list(range(-180, 180))

    years = list(range(args.year_start, args.year_end + 1))
    months = list(range(1, 13))

    print("=== JOB START ===")
    print(f"[{now_str()}] task_id={args.task_id} -> latitudes {band_lats}")
    print(f"[{now_str()}] nc_root: {args.nc_root}")
    print(f"[{now_str()}] out_root: {args.out_root}")
    print(f"[{now_str()}] band_dir: {band_dir}")
    print(f"[{now_str()}] years {years[0]}..{years[-1]} months 1..12")
    print(f"[{now_str()}] lon_block_size={args.lon_block_size} threshold={args.threshold}")
    print("=================")

    t0 = time.perf_counter()

    # Process manageable longitude blocks to limit file handles
    for lon_block in chunked(all_lons, args.lon_block_size):

        # Build point list for this block
        points = []
        for lat_deg in band_lats:
            # only one longitude at poles if you want; otherwise remove this
            lon_list = [0] if lat_deg in (-90, 90) else lon_block
            for lon_deg in lon_list:
                lat_i, lon_i = wgs84_to_index(lat_deg, lon_deg, lat_total, lon_total)
                out_path = os.path.join(band_dir, f"scf_lat{lat_deg:+03d}_lon{lon_deg:+04d}.csv")
                points.append((lat_deg, lon_deg, lat_i, lon_i, out_path))

        # Open writers for this block and write headers once
        handles = []
        writers = []
        for (_, _, _, _, out_path) in points:
            f = open(out_path, "w", newline="")
            w = csv.writer(f)
            write_header(w)
            handles.append(f)
            writers.append(w)

        try:
            for year in years:
                for month in months:
                    nc_path = os.path.join(args.nc_root, f"SolarCFs_ERA5_{year}_{month}_Org.nc")
                    if not os.path.exists(nc_path):
                        print(f"[{now_str()}] Missing: {nc_path} (skipping)")
                        continue

                    # Precompute the time columns once per month
                    ycol, mcol, dcol, hcol = month_time_columns(year, month)
                    n_hours = len(ycol)

                    with nc.Dataset(nc_path) as ds:
                        scf = ds["scf"]

                        # For each point, read its (time,) slice and stream write rows
                        for idx, (_, _, lat_i, lon_i, _) in enumerate(points):
                            arr = np.asarray(scf[:n_hours, lat_i, lon_i], dtype=np.float32)
                            arr[arr < args.threshold] = 0.0

                            # stream rows (no giant dataframe)
                            w = writers[idx]
                            # zip is pure Python; still much lighter than pandas templating
                            w.writerows(zip(ycol, mcol, dcol, hcol, arr))

                    print(f"[{now_str()}] Finished {year}-{month:02d} for lon_block {lon_block[0]}..{lon_block[-1]} "
                          f"({len(points)} points)")

        finally:
            for f in handles:
                f.close()

        print(f"[{now_str()}] Wrote {len(points)} CSVs for lon_block {lon_block[0]}..{lon_block[-1]}")

    elapsed = time.perf_counter() - t0
    print(f"[{now_str()}] DONE task_id={args.task_id} lat_{lat_start:+03d}_to_{lat_end:+03d} elapsed={elapsed/3600:.2f} hr")


if __name__ == "__main__":
    main()