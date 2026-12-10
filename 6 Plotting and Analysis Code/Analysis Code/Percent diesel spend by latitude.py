import pandas as pd

# File path
csv_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_M_d.csv"

# Read CSV
df = pd.read_csv(csv_path)

# Latitudes of interest
target_lats = [0, 30, 60]

# Loop and print percent diesel
for lat in target_lats:
    row = df[df["latitude"] == lat]

    if row.empty:
        print(f"Latitude {lat}: not found")
        continue

    system = row["avg_system_cost_per_h"].values[0]
    oil = row["avg_oil_cost_per_h"].values[0]

    percent = (oil / system) * 100

    print(f"Latitude {lat}: {percent:.2f}% diesel")