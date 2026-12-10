import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import pandas as pd
import numpy as np
from matplotlib.ticker import FormatStrFormatter
from matplotlib.colors import TwoSlopeNorm

# =========================================
# INPUT
# =========================================

csv_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\system_cost_grid_noCoC_M_wsb_M_d.csv"

diesel_cost = 0.416977820436751  # $/kWh

# =========================================
# LOAD DATA
# =========================================

grid = pd.read_csv(csv_path, index_col=0)

grid.index = pd.to_numeric(grid.index)
grid.columns = pd.to_numeric(grid.columns)

grid = grid.reindex(index=np.arange(-180, 180, 1))
grid = grid.reindex(columns=np.arange(90, -91, -1))

# Fix longitude shift
grid_shifted = pd.DataFrame(
    np.roll(grid.values, shift=0, axis=0),
    index=grid.index,
    columns=grid.columns
)

system_cost = grid_shifted.values.T
relative_cost = system_cost - diesel_cost

# =========================================
# NORMALIZATION
# =========================================

min_negative = np.nanmin(relative_cost)
max_positive = np.nanmax(relative_cost)

vmin_cap = -0.37
vmax_cap = 0.37
norm = TwoSlopeNorm(vmin=vmin_cap, vcenter=0, vmax=vmax_cap)

# =========================================
# GRID EDGES
# =========================================

lon_edges = np.arange(-180.5, 180.5, 1)
lat_edges = np.arange(90.5, -91.5, -1)

# =========================================
# PLOT (ORTHOGRAPHIC)
# =========================================

fig = plt.figure(figsize=(10, 10))

ax = plt.axes(projection=ccrs.EqualEarth())


ax.set_global()

# Thick coastlines
ax.coastlines(linewidth=2.5)
ax.add_feature(cfeature.BORDERS, linewidth=1.2)

# Plot data
mesh = ax.pcolormesh(
    lon_edges,
    lat_edges,
    relative_cost,
    cmap="bwr",
    norm=norm,
    transform=ccrs.PlateCarree(),
    shading="auto"
)

plt.tight_layout()

plt.savefig(
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\all_techs\all_M_wsb_M_d\system_cost_orthographic_noCoC.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()