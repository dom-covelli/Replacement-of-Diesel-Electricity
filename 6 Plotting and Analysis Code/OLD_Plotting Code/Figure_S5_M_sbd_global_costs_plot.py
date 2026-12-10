import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import pandas as pd
import numpy as np
from matplotlib.ticker import FormatStrFormatter
from scipy.interpolate import griddata

# Path to the aggregated system cost grid CSV
csv_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\sbd\system_cost_grid_M_sb_M_d.csv"

# =========================================
# READ SPARSE GRID
# =========================================

grid = pd.read_csv(csv_path, index_col=0)

# Make sure row/column labels are numeric
grid.index = pd.to_numeric(grid.index)      # longitudes
grid.columns = pd.to_numeric(grid.columns)  # latitudes

# Force expected sparse ordering
grid = grid.reindex(index=np.arange(-180, 180, 5))    # rows: -180, -175, ..., 175
grid = grid.reindex(columns=np.arange(90, -91, -5))   # cols: 90, 85, ..., -90

# =========================================
# INTERPOLATE TO 1° GRID WITH LONGITUDE WRAP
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

# Add wrapped copies in longitude so interpolation sees the dateline continuously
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

# Build dense 1° target grid
lon_dense = np.arange(-180, 180, 1)
lat_dense = np.arange(90, -91, -1)

lon_mesh_dense, lat_mesh_dense = np.meshgrid(lon_dense, lat_dense, indexing="ij")

# Main interpolation
grid_dense = griddata(
    points_wrap,
    values_wrap,
    (lon_mesh_dense, lat_mesh_dense),
    method="cubic"
)

# Fill edge NaNs with nearest-neighbor interpolation
grid_nearest = griddata(
    points_wrap,
    values_wrap,
    (lon_mesh_dense, lat_mesh_dense),
    method="nearest"
)

grid_dense = np.where(np.isnan(grid_dense), grid_nearest, grid_dense)

# =========================================
# FIX LONGITUDE SHIFT
# =========================================

grid_shifted = pd.DataFrame(
    np.roll(grid_dense, shift=0, axis=0),
    index=lon_dense,
    columns=lat_dense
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
    values,
    cmap="Spectral_r",
    vmin=0,
    vmax=1.00,
    transform=ccrs.PlateCarree(),
    shading="auto"
)

ax.set_title("Solar, Battery, Diesel", fontsize=23, pad=15)
'''
gl = ax.gridlines(draw_labels=True, linewidth=0.4, alpha=0.5, linestyle="--")
gl.top_labels = False
gl.right_labels = False
'''
cbar = plt.colorbar(
    mesh,
    ax=ax,
    orientation="vertical",
    pad=0.03,
    shrink=0.8,
    ticks=np.arange(0, 1.01, 0.1)
)

cbar.outline.set_linewidth(2)
cbar.ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
cbar.set_label("Cost ($/kWh)", fontsize=23, labelpad=10)
cbar.ax.tick_params(labelsize=23, width=2)

plt.tight_layout()

plt.savefig(
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\sbd\system_cost_grid_M_sb_M_d_plot.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()