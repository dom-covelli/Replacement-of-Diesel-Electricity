import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import matplotlib.colors as mcolors

plt.rcParams["font.family"] = "DejaVu Sans"

# Path to latitude averages CSV
csv_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_M_wsb_M_d.csv"

# Read file
df = pd.read_csv(csv_path)

# Sort so latitude runs from 90 → -90
df = df.sort_values("latitude", ascending=False).reset_index(drop=True)

# Extract columns
lat = df["latitude"].to_numpy()

# =========================================
# NEW: convert to sine latitude
# =========================================
x = np.sin(np.radians(lat))

# Tick locations (positions) and labels
tick_degs = np.array([-90, -30, 0, 30, 90])
tick_pos = np.sin(np.radians(tick_degs))

tick_degs = np.array([-90, -60, -30, 0, 30, 60, 90])
tick_pos = np.sin(np.radians(tick_degs))

solar = df["avg_solar_cost_per_h"].to_numpy()
wind = df["avg_wind_cost_per_h"].to_numpy()
battery = df["avg_battery_cost_per_h"].to_numpy()
oil = df["avg_oil_cost_per_h"].to_numpy()
coc = df["avg_coc_cost_per_h"].to_numpy()
total = df["avg_system_cost_per_h"].to_numpy()

# Build cumulative stacked lines
solar_cum = solar
wind_cum = solar + wind
battery_cum = solar + wind + battery
oil_cum = solar + wind + battery + oil
coc_cum = solar + wind + battery + oil + coc

# -----------------------------
# 1. Absolute-cost stacked plot
# -----------------------------
fig, ax = plt.subplots(figsize=(16, 8))

def pastelize(color, amount=0.5):
    c = np.array(mcolors.to_rgb(color))
    return tuple(c + (1 - c) * amount)

WIND_COLOR = pastelize("blue", 0.2)
SOLAR_COLOR = pastelize("orange", 0.2)
BATTERY_COLOR = pastelize("purple", 0.2)
OIL_COLOR = pastelize("dimgray", 0.2)
COC_COLOR = pastelize("green", 0.2)

# Filled regions (USE x INSTEAD OF lat)
ax.fill_between(x, 0, solar_cum, color=SOLAR_COLOR, alpha=1, label="Solar")
ax.fill_between(x, solar_cum, wind_cum, color="blue", alpha=1, label="Wind")
ax.fill_between(x, wind_cum, battery_cum, color="purple", alpha=1, label="Battery")
ax.fill_between(x, battery_cum, oil_cum, color="dimgray", alpha=1, label="Oil")
ax.fill_between(x, oil_cum, coc_cum, color="green", alpha=1, label="Cost of Carbon")

# Boundary lines
ax.plot(x, solar_cum, color=SOLAR_COLOR, linewidth=2)
ax.plot(x, wind_cum, color="blue", linewidth=2)
ax.plot(x, battery_cum, color="purple", linewidth=2)
ax.plot(x, oil_cum, color="dimgray", linewidth=2)
ax.plot(x, coc_cum, color="green", linewidth=2)

# Total line
ax.plot(x, total, color="black", linestyle="--", linewidth=2, label="Total system cost")

ax.set_title("Solar, Wind, Battery, Diesel, Cost of Carbon", fontsize=44)
ax.set_xlabel("Latitude", fontsize=44)
ax.set_ylabel("Cost ($/kWh)", fontsize=44)
ax.set_ylim(0, 0.40)

# =========================================
# NEW: sine-lat axis formatting
# =========================================
ax.set_xlim(-1, 1)
ax.set_xticks(tick_pos)
ax.set_xticklabels([f"{d}" for d in tick_degs])

ax.tick_params(axis='both', labelsize=44)

plt.tight_layout()
plt.show()

# -----------------------------
# 2. Percent-of-total plot
# -----------------------------

safe_total = np.where(total == 0, np.nan, total)

solar_pct = 100 * solar / safe_total
wind_pct = 100 * wind / safe_total
battery_pct = 100 * battery / safe_total
oil_pct = 100 * oil / safe_total
coc_pct = 100 * coc / safe_total

solar_pct_cum = solar_pct
wind_pct_cum = solar_pct + wind_pct
battery_pct_cum = solar_pct + wind_pct + battery_pct
oil_pct_cum = solar_pct + wind_pct + battery_pct + oil_pct
coc_pct_cum = solar_pct + wind_pct + battery_pct + oil_pct + coc_pct

fig, ax = plt.subplots(figsize=(16, 8))

# Filled regions
ax.fill_between(x, 0, solar_pct_cum, color=SOLAR_COLOR, alpha=1)
ax.fill_between(x, solar_pct_cum, wind_pct_cum, color=WIND_COLOR, alpha=1)
ax.fill_between(x, wind_pct_cum, battery_pct_cum, color=BATTERY_COLOR, alpha=1)
ax.fill_between(x, battery_pct_cum, oil_pct_cum, color=OIL_COLOR, alpha=1)
ax.fill_between(x, oil_pct_cum, coc_pct_cum, color=COC_COLOR, alpha=1)

# Lines
ax.plot(x, solar_pct_cum, color=SOLAR_COLOR, linewidth=2)
ax.plot(x, wind_pct_cum, color=WIND_COLOR, linewidth=2)
ax.plot(x, battery_pct_cum, color=BATTERY_COLOR, linewidth=2)
ax.plot(x, oil_pct_cum, color=OIL_COLOR, linewidth=2)
ax.plot(x, coc_pct_cum, color=COC_COLOR, linewidth=2)

ax.set_title("Solar, Wind, Battery, Diesel, Carbon Price", fontsize=36)
ax.set_xlabel("Latitude", fontsize=36)
ax.set_ylabel("Percent of Total Cost", fontsize=36)
ax.set_ylim(0, 100)

ax.set_xlim(-1, 1)
ax.set_xticks(tick_pos)
ax.set_xticklabels([f"{d}°" for d in tick_degs], rotation=45, ha='center')

ax.set_yticks(np.arange(0, 101, 20))
ax.yaxis.set_major_formatter(PercentFormatter(xmax=100))
ax.tick_params(axis='both', labelsize=36)



plt.tight_layout()
plt.savefig(
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\all_techs\all_M_wsb_M_d\latitude_averages_all_M_wsb_M_d_stacked_percent_sine_x.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()