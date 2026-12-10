import pandas as pd

path_base = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_M_d.csv"
path_wsb = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_M_wsb.csv"

df_base = pd.read_csv(path_base)
df_wsb = pd.read_csv(path_wsb)

target_lats = [0, 30, 45, 60]

for lat in target_lats:
    row_base = df_base[df_base["latitude"] == lat]
    row_wsb = df_wsb[df_wsb["latitude"] == lat]

    if row_base.empty or row_wsb.empty:
        print(f"Latitude {lat}: missing in one of the files")
        continue

    base_cost = row_base["avg_system_cost_per_h"].values[0]
    wsb_cost = row_wsb["avg_system_cost_per_h"].values[0]

    absolute_increase = wsb_cost - base_cost
    percent_increase = (absolute_increase / base_cost) * 100

    print(f"Latitude {lat}:")
    print(f"   noCoC system cost = {base_cost:.6f} $/kWh")
    print(f"   wsb-tech system cost = {wsb_cost:.6f} $/kWh")
    print(f"   absolute increase = {absolute_increase:+.6f} $/kWh")
    print(f"   percent increase = {percent_increase:+.2f}%")