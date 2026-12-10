import pandas as pd
import numpy as np

# =========================================
# INPUTS
# =========================================

base_dir = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs"

diesel_costs = {
    "L": 0.21550971,
    "M": 0.41697782,
    "H": 0.618445931
}

wsb_levels = ["L", "M", "H"]
diesel_levels = ["L", "M", "H"]

# =========================================
# FUNCTION
# =========================================

def percent_cheaper_than_diesel(grid, diesel_cost):
    values = grid.values.flatten()
    values = values[~np.isnan(values)]

    if len(values) == 0:
        return np.nan

    return (values < diesel_cost).mean() * 100

# =========================================
# MAIN LOOP
# =========================================

results = []

for wsb_level in wsb_levels:
    for diesel_level in diesel_levels:

        csv_path = rf"{base_dir}\system_cost_grid_all_{wsb_level}_wsb_{diesel_level}_d.csv"

        grid = pd.read_csv(csv_path, index_col=0)
        grid.index = pd.to_numeric(grid.index)
        grid.columns = pd.to_numeric(grid.columns)

        diesel_cost = diesel_costs[diesel_level]
        percent = percent_cheaper_than_diesel(grid, diesel_cost)

        results.append({
            "WSB_cost": wsb_level,
            "Diesel_cost": diesel_level,
            "Percent_cheaper": percent
        })

# =========================================
# OUTPUT
# =========================================

print("=== Percent of Locations Cheaper Than Diesel (WSBD + cost of carbon) ===\n")

for r in results:
    print(
        f"WSB {r['WSB_cost']} + Diesel {r['Diesel_cost']}: "
        f"{r['Percent_cheaper']:.2f}%"
    )
    
import pandas as pd
import numpy as np

# =========================================
# INPUTS
# =========================================

base_dir = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs"

diesel_costs = {
    "L": 0.21550971,
    "M": 0.41697782,
    "H": 0.618445931
}

wsb_levels = ["L", "M", "H"]
diesel_levels = ["L", "M", "H"]

# =========================================
# FUNCTION
# =========================================

def percent_latitudes_cheaper_than_diesel(df, diesel_cost):
    costs = pd.to_numeric(df["avg_system_cost_per_h"], errors="coerce")
    costs = costs.dropna()

    if len(costs) == 0:
        return np.nan

    return (costs < diesel_cost).mean() * 100

# =========================================
# MAIN LOOP
# =========================================

results = []

for wsb_level in wsb_levels:
    for diesel_level in diesel_levels:

        csv_path = rf"{base_dir}\latitude_averages_all_{wsb_level}_wsb_{diesel_level}_d.csv"

        df = pd.read_csv(csv_path)

        diesel_cost = diesel_costs[diesel_level]
        percent = percent_latitudes_cheaper_than_diesel(df, diesel_cost)

        results.append({
            "WSB_cost": wsb_level,
            "Diesel_cost": diesel_level,
            "Percent_of_latitudes_cheaper": percent
        })

# =========================================
# OUTPUT
# =========================================

print("=== Percent of Latitudes Whose Average Cost Is Cheaper Than Diesel (WSBD + cost of carbon) ===\n")

for r in results:
    print(
        f"WSB {r['WSB_cost']} + Diesel {r['Diesel_cost']}: "
        f"{r['Percent_of_latitudes_cheaper']:.2f}%"
    )