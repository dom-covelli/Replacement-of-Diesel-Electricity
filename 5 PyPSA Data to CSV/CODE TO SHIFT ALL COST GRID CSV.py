import os
import pandas as pd
import numpy as np

# =====================================================
# USER INPUT
# =====================================================

root_folder = r"C:\Users\covel\OneDrive\Desktop\Zenodo\5 PyPSA Data to CSV\Output Aggregate CSVs"

# =====================================================
# FIND AND ROLL ALL SYSTEM COST GRIDS
# =====================================================

total_files = 0

for current_folder, _, files in os.walk(root_folder):

    files_modified = 0

    for file in files:

        # Process only CSVs containing "system_cost_grid"
        if "system_cost_grid" in file.lower() and file.lower().endswith(".csv"):

            input_path = os.path.join(current_folder, file)

            # Read file
            df = pd.read_csv(input_path)

            # Keep longitude labels unchanged
            longitude = df.iloc[:, 0]

            # Roll data rows by 180 degrees
            data = df.iloc[:, 1:].to_numpy()
            rolled_data = np.roll(data, shift=180, axis=0)

            # Rebuild dataframe
            rolled_df = pd.DataFrame(rolled_data, columns=df.columns[1:])
            rolled_df.insert(0, df.columns[0], longitude)

            # Overwrite original file
            rolled_df.to_csv(input_path, index=False)

            files_modified += 1
            total_files += 1

    # Print one line per folder that contained matching files
    if files_modified > 0:
        print(f"{current_folder}")
        print(f"    Files modified: {files_modified}\n")

print("=" * 60)
print(f"Total files modified: {total_files}")
print("Done.")