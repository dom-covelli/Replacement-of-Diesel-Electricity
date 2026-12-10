import csv
from pathlib import Path

file_path = Path("wcf_lat+00_lon+000.csv")

with open(file_path, "r", newline="") as f:
    rows = list(csv.reader(f))

# Preserve the existing first cell
first_cell = rows[0][0]

# Replace header row
rows[0] = [
    first_cell,
    "Unnamed: 1",
    "Unnamed: 2",
    "Unnamed: 3",
    "Unnamed: 4"
]

with open(file_path, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerows(rows)

print("Header fixed.")