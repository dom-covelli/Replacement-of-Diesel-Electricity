import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import pandas as pd
import numpy as np
from matplotlib.ticker import FormatStrFormatter
from matplotlib.colors import TwoSlopeNorm
from matplotlib.ticker import FuncFormatter


# Path to the aggregated system cost grid CSV
csv_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\system_cost_grid_M_wsb.csv"

# Diesel cost for middle-cost case
diesel_cost = 0.41697782  # $/kWh

# Read the grid
grid = pd.read_csv(csv_path, index_col=0)

# Make sure row/column labels are numeric
grid.index = pd.to_numeric(grid.index)
grid.columns = pd.to_numeric(grid.columns)

# Force expected ordering
grid = grid.reindex(index=np.arange(-180, 180, 1))
grid = grid.reindex(columns=np.arange(90, -91, -1))

# Fix longitude shift
grid_shifted = pd.DataFrame(
    np.roll(grid.values, shift=0, axis=0),
    index=grid.index,
    columns=grid.columns
)

# Convert to plotting array
system_cost = grid_shifted.values.T

# Relative-to-diesel cost
relative_cost = system_cost - diesel_cost

# Find largest negative value
min_negative = np.nanmin(relative_cost)

# Cap positive side at $5/kWh
vmin_fixed = -0.4
vmax_fixed = 0.4
relative_cost_plot = np.clip(relative_cost, vmin_fixed, vmax_fixed)

# Create lon/lat edge arrays
lon_edges = np.arange(-180.5, 180.5, 1)
lat_edges = np.arange(90.5, -91.5, -1)

# Diverging normalization
norm = TwoSlopeNorm(vmin=vmin_fixed, vcenter=0, vmax=vmax_fixed)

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
    relative_cost_plot,
    cmap="bwr",
    norm=norm,
    transform=ccrs.PlateCarree(),
    shading="auto"
)

ax.set_title("System Cost Relative to Diesel Only", fontsize=23, pad=15)

#gl = ax.gridlines(draw_labels=True, linewidth=0.4, alpha=0.5, linestyle="--")
#gl.top_labels = False
#gl.right_labels = False

# Set tick label size
#gl.xlabel_style = {"size": 23}
#gl.ylabel_style = {"size": 23}
#gl.xpadding = 10
#gl.ypadding = 10

# ---------------------------
# Custom colorbar ticks
# ---------------------------

neg_ticks = np.linspace(vmin_fixed, 0, 4)
pos_ticks = np.linspace(0, vmax_fixed, 4)[1:]  # avoid duplicate 0
ticks = np.concatenate((neg_ticks, pos_ticks))

#ticks = np.linspace(vmin_fixed, vmax_fixed, 7)

cbar = plt.colorbar(
    mesh,
    ax=ax,
    orientation="horizontal",
    pad=0.06,
    fraction=0.06,   # ← controls height (mostly)
    aspect=29, 
    ticks=np.round(np.arange(-0.4, 0.401, 0.1), 2)
)

cbar.outline.set_linewidth(2)
cbar.ax.xaxis.set_major_formatter(
    FuncFormatter(lambda x, pos: f'{0.0 if abs(x) < 1e-10 else x:.2f}')
)
cbar.set_label("Cost Relative to Diesel ($/kWh)", fontsize=23, labelpad=10)
cbar.ax.tick_params(labelsize=23, width=2)

plt.tight_layout()

plt.savefig(
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\wsb\M_wsb\system_cost_grid_M_wsb_relative_to_diesel_capped5.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()