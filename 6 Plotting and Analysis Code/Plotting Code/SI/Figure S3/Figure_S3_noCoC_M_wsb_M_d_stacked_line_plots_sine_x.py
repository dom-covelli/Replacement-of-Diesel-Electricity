import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import matplotlib.colors as mcolors

# Path to latitude averages CSV
csv_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_M_d.csv"

# Read file
df = pd.read_csv(csv_path)

# Sort so latitude runs from 90 → -90
df = df.sort_values("latitude", ascending=False).reset_index(drop=True)

# Extract columns
lat = df["latitude"].to_numpy()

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
total = df["avg_system_cost_per_h"].to_numpy()

# Build cumulative stacked lines
solar_cum = solar
wind_cum = solar + wind
battery_cum = solar + wind + battery
oil_cum = solar + wind + battery + oil

# -----------------------------
# 1. Absolute-cost stacked line plot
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

# Filled stacked regions
ax.fill_between(lat, 0, solar_cum, color="orange", alpha=1, label="Solar")
ax.fill_between(lat, solar_cum, wind_cum, color="blue", alpha=1, label="Wind")
ax.fill_between(lat, wind_cum, battery_cum, color="purple", alpha=1, label="Battery")
ax.fill_between(lat, battery_cum, oil_cum, color="dimgray", alpha=1, label="Oil")

# Boundary lines
ax.plot(lat, solar_cum, color="orange", linewidth=2)
ax.plot(lat, wind_cum, color="blue", linewidth=2)
ax.plot(lat, battery_cum, color="purple", linewidth=2)
ax.plot(lat, oil_cum, color="dimgray", linewidth=2)

# Plot reported total as dashed line
ax.plot(lat, total, color="black", linestyle="--", linewidth=2, label="Total system cost")

ax.set_title("Solar, Wind, Battery, Diesel", fontsize=36)
ax.set_xlabel("Latitude", fontsize=36)
ax.set_ylabel("Cost ($/kWh)", fontsize=36)
ax.set_ylim(0, 0.40)
ax.set_xlim(lat.min(), lat.max())
ax.set_xticks(np.arange(-80, 81, 20))
ax.tick_params(axis='both', labelsize=36)


#ax.grid(True, alpha=0.3)
#ax.legend()
#ax.legend(frameon=False, fontsize=32, loc="center left", bbox_to_anchor=(1.02, 0.5))

plt.tight_layout()

plt.savefig(
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\noCoC\noCoC_M_wsb_M_d\latitude_averages_noCoC_M_wsb_M_d_stacked_cost.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()

# -----------------------------
# 2. Percent-of-total stacked line plot
# -----------------------------

safe_total = np.where(total == 0, np.nan, total)

solar_pct = 100 * solar / safe_total
wind_pct = 100 * wind / safe_total
battery_pct = 100 * battery / safe_total
oil_pct = 100 * oil / safe_total

solar_pct_cum = solar_pct
wind_pct_cum = solar_pct + wind_pct
battery_pct_cum = solar_pct + wind_pct + battery_pct
oil_pct_cum = solar_pct + wind_pct + battery_pct + oil_pct

fig, ax = plt.subplots(figsize=(16, 8))

# Filled regions
ax.fill_between(x, 0, solar_pct_cum, color=SOLAR_COLOR, alpha=1)
ax.fill_between(x, solar_pct_cum, wind_pct_cum, color=WIND_COLOR, alpha=1)
ax.fill_between(x, wind_pct_cum, battery_pct_cum, color=BATTERY_COLOR, alpha=1)
ax.fill_between(x, battery_pct_cum, oil_pct_cum, color=OIL_COLOR, alpha=1)

# Lines
ax.plot(x, solar_pct_cum, color=SOLAR_COLOR, linewidth=2)
ax.plot(x, wind_pct_cum, color=WIND_COLOR, linewidth=2)
ax.plot(x, battery_pct_cum, color=BATTERY_COLOR, linewidth=2)
ax.plot(x, oil_pct_cum, color=OIL_COLOR, linewidth=2)

ax.set_title("Solar, Wind, Battery, Diesel", fontsize=36)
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
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\noCoC\noCoC_M_wsb_M_d\latitude_averages_noCoC_M_wsb_M_d_stacked_percent.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()