import os
import re
import pickle
import pandas as pd

# =========================================
# USER PATHS
# =========================================

input_directory = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/output_data/all_M_wsb_L_d"
output_directory = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/aggregated output data"

os.makedirs(output_directory, exist_ok=True)

output_csv = os.path.join(output_directory, "latitude_averages_all_M_wsb_L_d.csv")

CAPEX_TO_PER_HOUR = 43824

# =========================================
# LAT/LON PARSER
# =========================================

lat_pattern = re.compile(r"lat_([+-]?\d+)")
lon_pattern = re.compile(r"lon_([+-]?\d+)")

def extract_lat_lon(filename):
    lat = int(lat_pattern.search(filename).group(1))
    lon = int(lon_pattern.search(filename).group(1))
    return lat, lon

# =========================================
# READ PICKLES
# =========================================

rows = []

for filename in os.listdir(input_directory):

    if not filename.endswith(".pickle"):
        continue

    filepath = os.path.join(input_directory, filename)

    try:
        lat, lon = extract_lat_lon(filename)

        with open(filepath, "rb") as f:
            data = pickle.load(f)

        component_results = data["component results"]
        case_results = data["case results"]

        system_cost = float(case_results["system cost [$/h]"].iloc[0])

        capex = component_results["Capital Expenditure [$]"]
        opex = component_results["Operational Expenditure [$]"]

        wind_capex = float(capex.get(("Generator", "onwind"), 0.0))
        solar_capex = float(capex.get(("Generator", "solar-utility"), 0.0))
        battery_capex = float(capex.get(("StorageUnit", "battery"), 0.0))
        battery_opex = float(opex.get(("StorageUnit", "battery"), 0.0))

        oil_capex = float(capex.get(("Generator", "oil"), 0.0))
        oil_opex = float(opex.get(("Generator", "oil"), 0.0))

        coc_opex = float(opex.get(("Link", "direct air capture"), 0.0))

        wind_cost = wind_capex / CAPEX_TO_PER_HOUR
        solar_cost = solar_capex / CAPEX_TO_PER_HOUR
        battery_cost = (battery_capex / CAPEX_TO_PER_HOUR) + (battery_opex / CAPEX_TO_PER_HOUR)
        oil_cost = (oil_capex / CAPEX_TO_PER_HOUR) + (oil_opex / CAPEX_TO_PER_HOUR)
        coc_cost = coc_opex / CAPEX_TO_PER_HOUR

        rows.append({
            "latitude": lat,
            "longitude": lon,
            "system_cost_per_h": system_cost,
            "wind_cost_per_h": wind_cost,
            "solar_cost_per_h": solar_cost,
            "battery_cost_per_h": battery_cost,
            "oil_cost_per_h": oil_cost,
            "coc_cost_per_h": coc_cost
        })

    except Exception as e:
        print(f"Skipping {filename}: {e}")

# =========================================
# BUILD DATAFRAME
# =========================================

df = pd.DataFrame(rows)

if df.empty:
    raise RuntimeError("No pickle files were successfully read.")

# =========================================
# AVERAGE BY LATITUDE
# =========================================

lat_avg = (
    df.groupby("latitude", as_index=False)
      .agg(
          n_points=("longitude", "count"),
          avg_system_cost_per_h=("system_cost_per_h", "mean"),
          avg_wind_cost_per_h=("wind_cost_per_h", "mean"),
          avg_solar_cost_per_h=("solar_cost_per_h", "mean"),
          avg_battery_cost_per_h=("battery_cost_per_h", "mean"),
          avg_oil_cost_per_h=("oil_cost_per_h", "mean"),
          avg_coc_cost_per_h=("coc_cost_per_h", "mean")
      )
      .sort_values("latitude", ascending=False)
)

# =========================================
# SAVE OUTPUT
# =========================================

lat_avg.to_csv(output_csv, index=False)

print("Aggregation complete.")
print("Output saved to:")
print(output_csv)