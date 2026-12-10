import pandas as pd
import numpy as np

# =========================================
# INPUTS
# =========================================

wsb_paths = {
    "L": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\system_cost_grid_L_wsb.csv",
    "M": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\system_cost_grid_M_wsb.csv",
    "H": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\system_cost_grid_H_wsb.csv"
}

diesel_costs = {
    "L": 0.21550971,
    "M": 0.41697782,
    "H": 0.618445931
}

# =========================================
# FUNCTION TO COMPUTE PERCENT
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

for wsb_key, path in wsb_paths.items():
    
    # Load grid
    grid = pd.read_csv(path, index_col=0)
    grid.index = pd.to_numeric(grid.index)
    grid.columns = pd.to_numeric(grid.columns)
    
    for diesel_key, diesel_cost in diesel_costs.items():
        
        percent = percent_cheaper_than_diesel(grid, diesel_cost)
        
        results.append({
            "WSB_cost": wsb_key,
            "Diesel_cost": diesel_key,
            "Percent_cheaper": percent
        })

# =========================================
# OUTPUT
# =========================================

print("=== Percent of Locations Cheaper Than Diesel ===\n")

for r in results:
    print(f"WSB {r['WSB_cost']} vs Diesel {r['Diesel_cost']}: "
          f"{r['Percent_cheaper']:.2f}%")
    
import pandas as pd
import numpy as np

# =========================================
# INPUTS
# =========================================

wsb_paths = {
    "L": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_L_wsb.csv",
    "M": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_M_wsb.csv",
    "H": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_H_wsb.csv"
}

diesel_costs = {
    "L": 0.21550971,
    "M": 0.41697782,
    "H": 0.618445931
}

# =========================================
# FUNCTION TO COMPUTE PERCENT OF LATITUDES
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

for wsb_key, path in wsb_paths.items():
    df = pd.read_csv(path)

    for diesel_key, diesel_cost in diesel_costs.items():
        percent = percent_latitudes_cheaper_than_diesel(df, diesel_cost)

        results.append({
            "WSB_cost": wsb_key,
            "Diesel_cost": diesel_key,
            "Percent_of_latitudes_cheaper": percent
        })

# =========================================
# OUTPUT
# =========================================

print("=== Percent of Latitudes Whose Average Cost Is Cheaper Than Diesel ===\n")

for r in results:
    print(
        f"WSB {r['WSB_cost']} vs Diesel {r['Diesel_cost']}: "
        f"{r['Percent_of_latitudes_cheaper']:.2f}%"
    )