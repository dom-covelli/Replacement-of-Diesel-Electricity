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

# =========================================
# LINE / MARKER STYLES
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
# READ ALL FILES FIRST
# =========================================

data = {}

for name, csv_path in paths.items():
    df = pd.read_csv(csv_path)
    df.columns = df.columns.str.strip()

    # Sort latitude from south to north
    df = df.sort_values(
        "latitude",
        ascending=True
    ).reset_index(drop=True)

    data[name] = df

# =========================================
# USE SWBD AS BASELINE
# =========================================

baseline_name = "Solar, Wind, Battery, Diesel"

baseline_df = data[baseline_name][
    ["latitude", "avg_system_cost_per_h"]
].copy()

baseline_df = baseline_df.rename(
    columns={
        "avg_system_cost_per_h": "baseline_cost"
    }
)

# =========================================
# PLOT
# =========================================

fig, ax = plt.subplots(figsize=(12, 30))

for name, df in data.items():
    merged = df.merge(
        baseline_df,
        on="latitude",
        how="inner"
    )

    lat = merged["latitude"].to_numpy()

    # Convert latitude to area-weighted sine coordinates
    x = np.sin(np.radians(lat))

    system_cost = merged[
        "avg_system_cost_per_h"
    ].to_numpy()

    baseline_cost = merged[
        "baseline_cost"
    ].to_numpy()

    percent_of_swbd = (
        system_cost / baseline_cost
    ) * 100.0

    ax.plot(
        x,
        percent_of_swbd,
        linestyle=styles[name]["linestyle"],
        color=styles[name]["color"],
        linewidth=styles[name]["linewidth"],
        label=styles[name]["label"]
    )

# =========================================
# LOGARITHMIC Y-AXIS
# =========================================

ax.set_yscale("log")

# Major ticks with numerical labels
major_yticks = [
    100, 200, 300, 400, 500, 600, 700, 800, 900, 1000,
]

ax.yaxis.set_major_locator(
    FixedLocator(major_yticks)
)

ax.yaxis.set_major_formatter(
    FuncFormatter(
        lambda value, position: f"{value:g}%"
    )
)
'''
# Minor ticks without numerical labels
minor_yticks = [
    # 100–200: every 10%
    200,

    # 200–500: two intermediate ticks
    300, 400, 500,

    # 500–1000: four intermediate ticks
    600, 700, 800, 900,
]

ax.yaxis.set_minor_locator(
    FixedLocator(minor_yticks)
)
'''
# Do not put labels on minor ticks
ax.yaxis.set_minor_formatter(
    FuncFormatter(lambda value, position: "")
)

ax.set_ylim(90, 1000)

# =========================================
# X-AXIS FORMATTING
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
# LABELS AND FORMATTING
# =========================================

ax.set_xlabel(
    "Latitude\n(area-weighted)",
    fontsize=54,
    labelpad=5
)

ax.set_ylabel(
    "Cost vs. Solar, Wind, Battery, and Diesel System",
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
    which="major",
    labelsize=54,
    length=14,
    pad=10,
    width=5
)

ax.tick_params(
    axis="y",
    which="minor",
    length=10,
    width=5
)

for spine in ax.spines.values():
    spine.set_linewidth(5)

plt.tight_layout()

output_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\system_cost_vs_latitude_area_weighted_log_scale.png"

plt.savefig(
    output_path,
    dpi=600,
    bbox_inches="tight"
)

plt.show()