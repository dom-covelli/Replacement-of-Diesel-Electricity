import pandas as pd

path_base = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_H_wsb_L_d.csv"

df_base = pd.read_csv(path_base)

diesel_cost = 0.21550971

target_lats = [0, 30, 60]

print("=== Percent Change vs Diesel-Only ===\n")

for lat in target_lats:
    row = df_base[df_base["latitude"] == lat]

    if row.empty:
        print(f"Latitude {lat}: missing in file")
        continue

    system_cost = row["avg_system_cost_per_h"].values[0]

    absolute_change = system_cost - diesel_cost
    percent_change = (absolute_change / diesel_cost) * 100

    percent_savings = (1 - system_cost / diesel_cost) * 100

    print(f"Latitude {lat}:")
    print(f"   System cost = {system_cost:.6f} $/kWh")
    print(f"   Diesel cost = {diesel_cost:.6f} $/kWh")
    print(f"   absolute change = {absolute_change:+.6f} $/kWh")
    print(f"   percent change = {percent_change:+.2f}%")
    print(f"   percent savings = {percent_savings:.2f}%")