import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import cartopy.crs as ccrs
import cartopy.feature as cfeature

plt.rcParams["font.family"] =" DejaVu Sans"

# =====================================================
# USER INPUTS
# =====================================================

input_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\Avg cfs\average_scf_grid.csv"
output_png = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\avg cfs\average_scf_grid_plot_EE.png"

# =====================================================
# READ GRID
# rows = longitude  -180 to 179
# cols = latitude    90 to -90
# =====================================================

grid = pd.read_csv(input_csv, index_col=0)

# Make sure labels are numeric
grid.index = pd.to_numeric(grid.index)      # longitudes
grid.columns = pd.to_numeric(grid.columns)  # latitudes

# Force expected ordering
grid = grid.reindex(index=np.arange(-180, 180, 1))
grid = grid.reindex(columns=np.arange(90, -91, -1))

# =====================================================
# APPLY np.roll TO LONGITUDE AXIS
# =====================================================
# This matches the same fix you've been using before.
# Since rows are longitude, roll along axis 0.

rolled_values = np.roll(grid.values, shift=0, axis=0)

# =====================================================
# TRANSPOSE FOR PCOLORMESH
# pcolormesh expects:
#   lat dimension first
#   lon dimension second
# So convert from (lon, lat) -> (lat, lon)
# =====================================================

values = rolled_values.T

# Create lon/lat edge arrays for pcolormesh
lon_edges = np.arange(-180.5, 180.5, 1)
lat_edges = np.arange(90.5, -91.5, -1)

# =====================================================
# PLOT
# =====================================================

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

ax.set_title("Average Solar Capacity Factor 2015-2019", fontsize=23, pad=15)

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
cbar.set_label("Average Solar Capacity Factor", fontsize=23, labelpad=10)
cbar.ax.tick_params(labelsize=23, width=2)

plt.tight_layout()

plt.savefig(
    output_png,
    dpi=600,
    bbox_inches="tight"
)

plt.show()