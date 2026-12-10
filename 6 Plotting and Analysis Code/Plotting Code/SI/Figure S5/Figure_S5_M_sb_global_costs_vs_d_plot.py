import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import pandas as pd
import numpy as np
from matplotlib.ticker import FormatStrFormatter
from matplotlib.colors import TwoSlopeNorm
from scipy.interpolate import griddata

# Path to the aggregated system cost grid CSV
csv_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\sb\system_cost_grid_M_sb.csv"

# Diesel cost for middle-cost case
diesel_cost = 0.41697782  # $/kWh

# =========================================
# READ SPARSE GRID
# =========================================

grid = pd.read_csv(csv_path, index_col=0)

# Make sure row/column labels are numeric
grid.index = pd.to_numeric(grid.index)      # longitudes
grid.columns = pd.to_numeric(grid.columns)  # latitudes

# Force expected sparse ordering
grid = grid.reindex(index=np.arange(-180, 180, 5))     # -180, -175, ..., 175
grid = grid.reindex(columns=np.arange(90, -91, -5))    # 90, 85, ..., -90

# =========================================
# CONVERT SPARSE GRID TO POINTS
# =========================================

lon_sparse = grid.index.to_numpy()
lat_sparse = grid.columns.to_numpy()

lon_mesh_sparse, lat_mesh_sparse = np.meshgrid(lon_sparse, lat_sparse, indexing="ij")
values_sparse = grid.values

# Flatten and remove NaNs
points = np.column_stack((lon_mesh_sparse.ravel(), lat_mesh_sparse.ravel()))
values = values_sparse.ravel()

valid = ~np.isnan(values)
points_valid = points[valid]
values_valid = values[valid]

# =========================================
# ADD LONGITUDE WRAP FOR INTERPOLATION
# =========================================

points_wrap = np.vstack([
    points_valid,
    np.column_stack((points_valid[:, 0] - 360, points_valid[:, 1])),
    np.column_stack((points_valid[:, 0] + 360, points_valid[:, 1]))
])

values_wrap = np.hstack([
    values_valid,
    values_valid,
    values_valid
])

# =========================================
# BUILD DENSE 1° TARGET GRID
# =========================================

lon_dense = np.arange(-180, 180, 1)
lat_dense = np.arange(90, -91, -1)

lon_mesh_dense, lat_mesh_dense = np.meshgrid(lon_dense, lat_dense, indexing="ij")

# =========================================
# INTERPOLATE
# =========================================

system_cost_dense = griddata(
    points_wrap,
    values_wrap,
    (lon_mesh_dense, lat_mesh_dense),
    method="cubic"
)

# Fill any remaining NaNs near edges with nearest-neighbor interpolation
system_cost_nearest = griddata(
    points_wrap,
    values_wrap,
    (lon_mesh_dense, lat_mesh_dense),
    method="nearest"
)

system_cost_dense = np.where(np.isnan(system_cost_dense), system_cost_nearest, system_cost_dense)

# =========================================
# FIX LONGITUDE SHIFT FOR PLOTTING
# =========================================

grid_shifted = np.roll(system_cost_dense, shift=0, axis=0)

# Convert to plotting array
system_cost = grid_shifted.T

# =========================================
# RELATIVE-TO-DIESEL COST
# =========================================

relative_cost = system_cost - diesel_cost

# Find largest negative value
min_negative = np.nanmin(relative_cost)
min_negative = -0.4
max_positive = 0.4

# Cap positive side at $5/kWh
relative_cost_plot = np.clip(relative_cost, min_negative, max_positive)

# =========================================
# CREATE LON/LAT EDGE ARRAYS
# =========================================

lon_edges = np.arange(-180.5, 180.5, 1)
lat_edges = np.arange(90.5, -91.5, -1)

# Diverging normalization
norm = TwoSlopeNorm(vmin=min_negative, vcenter=0, vmax=max_positive)

# =========================================
# PLOT
# =========================================

fig = plt.figure(figsize=(16, 8))
ax = plt.axes(projection=ccrs.EqualEarth())

for spine in ax.spines.values():
    spine.set_linewidth(2) 

ax.add_feature(cfeature.COASTLINE, linewidth=0.8)
ax.add_feature(cfeature.BORDERS, linestyle=":", linewidth=0.5)

mesh = ax.pcolormesh(
    lon_edges,
    lat_edges,
    relative_cost_plot,
    cmap="bwr",
    norm=norm,
    transform=ccrs.PlateCarree(),
    shading="auto"
)

ax.set_title("Solar and Battery System Cost Relative to Diesel", fontsize=23, pad=15)
'''
gl = ax.gridlines(draw_labels=True, linewidth=0.4, alpha=0.5, linestyle="--")
gl.top_labels = False
gl.right_labels = False
'''
# =========================================
# CUSTOM COLORBAR TICKS
# =========================================

# Create negative ticks automatically
neg_ticks = np.linspace(min_negative, 0, 4)

# Positive ticks fixed
pos_ticks = np.linspace(0, max_positive, 4)[1:]
ticks = np.concatenate((neg_ticks, pos_ticks))

cbar = plt.colorbar(
    mesh,
    ax=ax,
    orientation="vertical",
    pad=0.03,
    shrink=0.8,
    ticks = np.where(np.isclose(np.arange(-0.4, 0.401, 0.1), 0), 0.0, np.arange(-0.4, 0.401, 0.1))
)

cbar.outline.set_linewidth(2)
cbar.ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
cbar.set_label("Cost Relative to Diesel ($/kWh)", fontsize=23, labelpad=10)
cbar.ax.tick_params(labelsize=23, width=2)


plt.tight_layout()

plt.savefig(
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\sb\system_cost_grid_M_sb_relative_to_diesel_capped5.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()