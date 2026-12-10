import pandas as pd

# =========================================
# FILE PATHS
# =========================================

wind_cf_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\Avg cfs\average_wcf_grid.csv"
solar_cf_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\Avg cfs\average_scf_grid.csv"
wind_drought_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\Avg cfs\low_wind_days_grid.csv"
solar_drought_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\Avg cfs\low_solar_days_grid.csv"
cost_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\system_cost_grid_noCoC_M_wsb_M_d.csv"

output_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\XGBoost\cost_prediction_inputs.csv"

# =========================================
# HELPER: grid → long format
# =========================================

def grid_to_long(path, value_name):
    df = pd.read_csv(path, index_col=0)

    df.index = pd.to_numeric(df.index)      # longitude
    df.columns = pd.to_numeric(df.columns)  # latitude

    df_long = df.stack().reset_index()
    df_long.columns = ["longitude", "latitude", value_name]

    return df_long

# =========================================
# LOAD AND CONVERT
# =========================================

wind_cf = grid_to_long(wind_cf_path, "avg_wind_cf")
solar_cf = grid_to_long(solar_cf_path, "avg_solar_cf")
wind_drought = grid_to_long(wind_drought_path, "wind_droughts")
solar_drought = grid_to_long(solar_drought_path, "solar_droughts")
cost = grid_to_long(cost_path, "system_cost")

# =========================================
# MERGE ALL
# =========================================

df = wind_cf.merge(solar_cf, on=["latitude", "longitude"])
df = df.merge(wind_drought, on=["latitude", "longitude"])
df = df.merge(solar_drought, on=["latitude", "longitude"])
df = df.merge(cost, on=["latitude", "longitude"])

# Exclude both geographic poles
df = df[~df["latitude"].isin([90, -90])]

df = df.dropna()

# =========================================
# SAVE
# =========================================

df.to_csv(output_csv, index=False)

print("Saved:", output_csv)
print(df.head())

print(f"Total locations: {len(df):,}")
print(f"Expected locations: 64,440")
print(f"Polar locations: {df['latitude'].isin([90, -90]).sum()}")
print(f"Duplicate coordinates: {df.duplicated(['latitude', 'longitude']).sum()}")