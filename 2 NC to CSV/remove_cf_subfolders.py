import os
import shutil
import time
from collections import Counter

root_dir = r"/central/groups/lewisgroup/Dominic Diesel/Optimized Systems/clab_pypsa/ERA_5_Capacity_Factors/CSV_Solar_CFs_New_Indexing"

start_time = time.time()
last_update = start_time

# ============================================================
# Find duplicate filenames
# ============================================================

print("Scanning for CSV files...")

all_csv_names = []
all_csv_paths = []

for dirpath, dirnames, filenames in os.walk(root_dir):
    for filename in filenames:
        if filename.lower().endswith(".csv"):
            all_csv_names.append(filename)
            all_csv_paths.append((dirpath, filename))

counts = Counter(all_csv_names)
duplicates = {name: count for name, count in counts.items() if count > 1}

print("=" * 60)
print("DUPLICATE FILENAME CHECK")
print("=" * 60)

if duplicates:
    print(f"Found {len(duplicates)} duplicate filename(s):")
    for name, count in sorted(duplicates.items()):
        print(f"{name} ({count} copies)")
else:
    print("No duplicate filenames found.")

print()

total_csvs = len(all_csv_paths)
print(f"Total CSV files found: {total_csvs:,}")
print()

# ============================================================
# Move CSVs
# ============================================================

moved = 0
skipped = 0

for i, (dirpath, filename) in enumerate(all_csv_paths, start=1):

    if dirpath == root_dir:
        continue

    src = os.path.join(dirpath, filename)
    dst = os.path.join(root_dir, filename)

    if os.path.exists(dst):
        skipped += 1
    else:
        shutil.move(src, dst)
        moved += 1

    now = time.time()

    if now - last_update >= 30:

        pct = 100 * i / total_csvs
        elapsed = now - start_time

        rate = i / elapsed

        remaining = total_csvs - i

        eta_sec = remaining / rate if rate > 0 else 0

        print(
            f"[{elapsed/60:.1f} min] "
            f"{i:,}/{total_csvs:,} "
            f"({pct:.1f}%) "
            f"Moved={moved:,} "
            f"Skipped={skipped:,} "
            f"ETA={eta_sec/60:.1f} min"
        )

        last_update = now

# ============================================================
# Remove empty directories
# ============================================================

print("\nRemoving empty directories...")

removed_dirs = 0

for dirpath, dirnames, filenames in os.walk(root_dir, topdown=False):

    if dirpath == root_dir:
        continue

    try:
        os.rmdir(dirpath)
        removed_dirs += 1
    except OSError:
        pass

# ============================================================
# Final count
# ============================================================

root_csv_count = sum(
    1
    for f in os.listdir(root_dir)
    if os.path.isfile(os.path.join(root_dir, f))
    and f.lower().endswith(".csv")
)

total_elapsed = time.time() - start_time

print("\n" + "=" * 60)
print("DONE")
print("=" * 60)
print(f"Moved CSVs          : {moved:,}")
print(f"Skipped CSVs        : {skipped:,}")
print(f"Removed directories : {removed_dirs:,}")
print(f"CSVs in root folder : {root_csv_count:,}")
print(f"Elapsed time        : {total_elapsed/60:.1f} minutes")
print("=" * 60)