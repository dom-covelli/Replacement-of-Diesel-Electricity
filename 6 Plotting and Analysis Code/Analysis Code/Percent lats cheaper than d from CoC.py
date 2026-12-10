import pandas as pd
import numpy as np

# =========================================
# INPUTS
# =========================================

csv_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\system_cost_grid_all_M_wsb_M_d.csv"

diesel_cost = 0.41697782

target_lats = [0, 30, 60]

# =========================================
# LOAD DATA
# =========================================

grid = pd.read_csv(csv_path, index_col=0)

# Convert to numeric
grid.index = pd.to_numeric(grid.index)      # longitudes
grid.columns = pd.to_numeric(grid.columns)  # latitudes

# =========================================
# CALCULATE PERCENTAGES
# =========================================

print("=== Percent of Locations Cheaper Than Diesel ===\n")

for lat in target_lats:
    
    if lat not in grid.columns:
        print(f"Latitude {lat} not found in dataset")
        continue
    
    # Get all longitudes at this latitude
    costs = grid[lat]
    
    # Remove NaNs (just in case)
    costs = costs.dropna()
    
    # Fraction cheaper than diesel
    fraction = (costs < diesel_cost).mean()
    
    percent = fraction * 100
    
    print(f"Latitude {lat}°: {percent:.2f}% of locations cheaper than diesel")