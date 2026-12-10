import os
import re
import pickle
import pandas as pd

# =========================================
# USER PATHS
# =========================================

base_input_directory = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/output_data"
output_directory = r"/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/aggregated output data"

os.makedirs(output_directory, exist_ok=True)

CAPEX_TO_PER_HOUR = 43824

# =========================================
# CASE SETTINGS
# =========================================

solar_costs = ["H", "M", "L"]
diesel_costs = ["H", "M", "L"]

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
# PROCESS EACH CASE
# =========================================

for s_cost in solar_costs:
    for d_cost in diesel_costs:

        case_folder_name = f"{s_cost}_sb_{d_cost}_d"
        input_directory = os.path.join(base_input_directory, case_folder_name)
        output_csv = os.path.join(
            output_directory,
            f"latitude_averages_{case_folder_name}.csv"
        )

        if not os.path.isdir(input_directory):
            print(f"Skipping {case_folder_name}: folder not found")
            continue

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

                solar_capex = float(capex.get(("Generator", "solar-utility"), 0.0))

                battery_capex = float(capex.get(("StorageUnit", "battery"), 0.0))
                battery_opex = float(opex.get(("StorageUnit", "battery"), 0.0))

                oil_capex = float(capex.get(("Generator", "oil"), 0.0))
                oil_opex = float(opex.get(("Generator", "oil"), 0.0))

                solar_cost = solar_capex / CAPEX_TO_PER_HOUR
                battery_cost = (battery_capex / CAPEX_TO_PER_HOUR) + (battery_opex / CAPEX_TO_PER_HOUR)
                oil_cost = (oil_capex / CAPEX_TO_PER_HOUR) + (oil_opex / CAPEX_TO_PER_HOUR)

                rows.append({
                    "latitude": lat,
                    "longitude": lon,
                    "system_cost_per_h": system_cost,
                    "solar_cost_per_h": solar_cost,
                    "battery_cost_per_h": battery_cost,
                    "oil_cost_per_h": oil_cost
                })

            except Exception as e:
                print(f"Skipping {filename} in {case_folder_name}: {e}")

        df = pd.DataFrame(rows)

        if df.empty:
            print(f"Skipping {case_folder_name}: no pickle files were successfully read")
            continue

        # =========================================
        # AVERAGE BY LATITUDE
        # =========================================

        lat_avg = (
            df.groupby("latitude", as_index=False)
              .agg(
                  n_points=("longitude", "count"),
                  avg_system_cost_per_h=("system_cost_per_h", "mean"),
                  avg_solar_cost_per_h=("solar_cost_per_h", "mean"),
                  avg_battery_cost_per_h=("battery_cost_per_h", "mean"),
                  avg_oil_cost_per_h=("oil_cost_per_h", "mean")
              )
              .sort_values("latitude", ascending=False)
        )

        # =========================================
        # SAVE OUTPUT
        # =========================================

        lat_avg.to_csv(output_csv, index=False)

        print(f"Saved: {output_csv}   rows={len(lat_avg)}")