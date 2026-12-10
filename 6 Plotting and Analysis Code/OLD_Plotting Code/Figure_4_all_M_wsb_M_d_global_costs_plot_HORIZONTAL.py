import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import pandas as pd
import numpy as np
from matplotlib.ticker import FormatStrFormatter

# Path to the aggregated system cost grid CSV
csv_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\system_cost_grid_all_M_wsb_M_d.csv"

# Read the grid
grid = pd.read_csv(csv_path, index_col=0)

# Make sure row/column labels are numeric
grid.index = pd.to_numeric(grid.index)      # longitudes
grid.columns = pd.to_numeric(grid.columns)  # latitudes

# Force expected ordering from your file format
grid = grid.reindex(index=np.arange(-180, 180, 1))   # rows: -180 to 179
grid = grid.reindex(columns=np.arange(90, -91, -1))  # cols: 90 to -90

# ---- IMPORTANT FIX ----
# If the data is shifted relative to coastlines, roll longitude by 180 degrees.
# Since each row is 1 degree of longitude, shift by 180 rows.
grid_shifted = pd.DataFrame(
    np.roll(grid.values, shift=0, axis=0),
    index=grid.index,
    columns=grid.columns
)

# Convert to plotting arrays
longitudes = grid_shifted.index.values
latitudes = grid_shifted.columns.values
values = grid_shifted.values.T   # shape: (lat, lon)

# Optional clipping
values = np.clip(values, None, 1.0)

# Create lon/lat edge arrays for pcolormesh
lon_edges = np.arange(-180.5, 180.5, 1)
lat_edges = np.arange(90.5, -91.5, -1)

# Plot
fig = plt.figure(figsize=(16, 8))
ax = plt.axes(projection=ccrs.EqualEarth())

ax.add_feature(cfeature.COASTLINE, linewidth=0.8)
ax.add_feature(cfeature.BORDERS, linestyle=":", linewidth=0.5)

for spine in ax.spines.values():
    spine.set_linewidth(2) 

mesh = ax.pcolormesh(
    lon_edges,
    lat_edges,
    values,
    cmap="Spectral_r",
    vmin=0,
    vmax=0.4,
    transform=ccrs.PlateCarree(),
    shading="auto"
)

ax.set_title("Solar, Wind, Battery, Diesel, Carbon Price", fontsize=23, pad=15)

#gl = ax.gridlines(draw_labels=True, linewidth=0.4, alpha=0.5, linestyle="--")
#gl.top_labels = False
#gl.right_labels = False

# Set tick label size
#gl.xlabel_style = {"size": 23}
#gl.ylabel_style = {"size": 23}
#gl.xpadding = 10
#gl.ypadding = 10

cbar = plt.colorbar(
    mesh,
    ax=ax,
    orientation="horizontal",
    pad=0.06,
    fraction=0.06,   # ← controls height (mostly)
    aspect=29, 
    ticks=np.arange(0, 1.01, 0.05)
)

cbar.outline.set_linewidth(2)
cbar.ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
cbar.set_label("Cost ($/kWh)", fontsize=23, labelpad=10)
cbar.ax.tick_params(labelsize=23, width=2)

plt.tight_layout()

plt.savefig(
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\all_techs\all_M_wsb_M_d\system_cost_grid_all_M_wsb_M_d_plot.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()