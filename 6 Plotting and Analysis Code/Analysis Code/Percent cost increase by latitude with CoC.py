import pandas as pd

path_base = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_M_d.csv"
path_all = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_M_wsb_M_d.csv"

df_base = pd.read_csv(path_base)
df_all = pd.read_csv(path_all)

target_lats = [0, 30, 60]

for lat in target_lats:
    row_base = df_base[df_base["latitude"] == lat]
    row_all = df_all[df_all["latitude"] == lat]

    if row_base.empty or row_all.empty:
        print(f"Latitude {lat}: missing in one of the files")
        continue

    base_cost = row_base["avg_system_cost_per_h"].values[0]
    all_cost = row_all["avg_system_cost_per_h"].values[0]

    absolute_increase = all_cost - base_cost
    percent_increase = (absolute_increase / base_cost) * 100

    print(f"Latitude {lat}:")
    print(f"   noCoC system cost = {base_cost:.6f} $/kWh")
    print(f"   all-tech system cost = {all_cost:.6f} $/kWh")
    print(f"   absolute increase = {absolute_increase:+.6f} $/kWh")
    print(f"   percent increase = {percent_increase:+.2f}%")