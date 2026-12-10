import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter

# =========================================
# FILE PATHS
# =========================================

paths = {
    "Solar, Wind, Battery, Diesel": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_M_d.csv",
    "Solar, Wind, Battery, Diesel, Cost of Carbon": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_M_wsb_M_d.csv",
    "Solar, Wind, Battery": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_M_wsb.csv",
}

diesel_cost = 0.41697782  # $/kWh
diesel_percent = 100.0

# =========================================
# LINE STYLES
# =========================================

styles = {
    "Solar, Wind, Battery, Diesel": {
        "linestyle": "-",
        "color": "blue",
        "linewidth": 7,
        "label": "Solar, Wind, Battery,\nDiesel"
    },
    "Solar, Wind, Battery, Diesel, Cost of Carbon": {
        "linestyle": "-",
        "color": "black",
        "linewidth": 7,
        "label": "Solar, Wind, Battery,\nDiesel, Cost of Carbon"
    },
    "Solar, Wind, Battery": {
        "linestyle": "-",
        "color": "red",
        "linewidth": 7,
        "label": "Solar, Wind, Battery"
    },
}

# =========================================
# READ DATA
# =========================================

data = {}

for name, csv_path in paths.items():
    df = pd.read_csv(csv_path)
    df.columns = df.columns.str.strip()

    df = df.sort_values(
        "latitude",
        ascending=True
    ).reset_index(drop=True)

    # Convert system cost to percent of diesel-only cost
    df["percent_of_diesel_cost"] = (
        df["avg_system_cost_per_h"] / diesel_cost
    ) * 100

    # Convert latitude to sine-weighted coordinates
    df["weighted_latitude"] = np.sin(
        np.radians(df["latitude"])
    )

    data[name] = df

# =========================================
# PLOT
# =========================================

fig, ax = plt.subplots(figsize=(12, 30))

for name, df in data.items():
    weighted_latitude = df["weighted_latitude"].to_numpy()
    percent_cost = df["percent_of_diesel_cost"].to_numpy()

    ax.plot(
        weighted_latitude,
        percent_cost,
        linestyle=styles[name]["linestyle"],
        color=styles[name]["color"],
        linewidth=styles[name]["linewidth"],
        label=styles[name]["label"]
    )

# =========================================
# DIESEL REFERENCE LINE
# =========================================

ax.axhline(
    y=diesel_percent,
    color="gray",
    linestyle="-",
    linewidth=8,
    label="Diesel Cost",
    zorder=10
)

# =========================================
# LOGARITHMIC Y-AXIS
# =========================================

ax.set_yscale("log")

yticks = [10, 100, 1000]


ax.yaxis.set_major_locator(
    FixedLocator(yticks)
)

ax.yaxis.set_major_formatter(
    FuncFormatter(
        lambda value, position: f"{value:g}%"
    )
)

ax.set_ylim(10, 1000)

# =========================================
# AREA-WEIGHTED LATITUDE X-AXIS
# =========================================

tick_lats = np.array([
    -90,
    -30,
    0,
    30,
    90
])

tick_positions = np.sin(
    np.radians(tick_lats)
)

ax.set_xticks(tick_positions)
ax.set_xticklabels(
    [f"{lat}°" for lat in tick_lats]
)
ax.set_xlim(-1, 1)

# =========================================
# AXIS LABELS AND FORMATTING
# =========================================

ax.set_xlabel(
    "Latitude\n(area weighted)",
    fontsize=54,
    labelpad=6
)

ax.set_ylabel(
    "Cost vs. Diesel-Only System",
    fontsize=54,
    labelpad=20
)

plt.setp(
    ax.get_xticklabels(),
    rotation=45,
    ha="center"
)

ax.tick_params(
    axis="both",
    labelsize=54,
    length=14,
    pad=10,
    width=5
)

ax.tick_params(
    axis="y",
    which="minor",
    length=14,
    width=5
)

for spine in ax.spines.values():
    spine.set_linewidth(5)

# Optional
# ax.grid(True, which="both", alpha=0.3)
# ax.legend(frameon=False, fontsize=54)

plt.tight_layout()

output_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\percent_diesel_cost_vs_area_weighted_latitude_log_scale.png"

plt.savefig(
    output_path,
    dpi=600,
    bbox_inches="tight"
)

plt.show()