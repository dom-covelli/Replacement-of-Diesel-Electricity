import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter

# =========================================
# FILE PATHS
# =========================================

paths = {
    "Solar, Wind, Battery, Diesel": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_M_d.csv",
    "Solar, Wind, Battery, Diesel, Carbon Price": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_M_wsb_M_d.csv",
    "Solar, Wind, Battery": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_M_wsb.csv",
}

diesel_cost = 0.41697782  # $/kWh
diesel_percent = 0.0

# =========================================
# LINE STYLES
# =========================================

styles = {
    "Solar, Wind, Battery, Diesel": {
        "linestyle": "-",
        "color": "blue",
        "linewidth": 2.2,
        "label": "Solar, Wind, Battery,\nDiesel"
    },
    "Solar, Wind, Battery, Diesel, Carbon Price": {
        "linestyle": "-",
        "color": "purple",
        "linewidth": 2.2,
        "label": "Solar, Wind, Battery,\nDiesel, Carbon Price"
    },
    "Solar, Wind, Battery": {
        "linestyle": "-",
        "color": "green",
        "linewidth": 2.2,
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

    # Percentage cost increase/decrease relative to diesel-only cost
    df["percent_of_diesel_cost"] = (
        df["avg_system_cost_per_h"] / diesel_cost - 1
    ) * 100

    # Convert latitude to sine-weighted coordinates
    df["weighted_latitude"] = np.sin(
        np.radians(df["latitude"])
    )

    data[name] = df

# =========================================
# PLOT
# =========================================

fig = plt.figure(figsize=(14, 12))

gs = fig.add_gridspec(
    3, 3,
    hspace=0.3,
    wspace=0.3
)

ax = fig.add_subplot(gs[1, 1])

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
    color="black",
    linestyle="-",
    linewidth=2.2,
    label="Diesel-Only",
    zorder=10
)

# =========================================
# LINEAR Y-AXIS
# =========================================

ax.set_yscale("linear")

yticks = [-100, -50, 0, 50, 100, 150, 200]
ax.yaxis.set_major_locator(FixedLocator(yticks))
ax.yaxis.set_major_formatter(
    FuncFormatter(lambda value, position: f"{value:+g}%" if value > 0 else f"{value:g}%")
)
ax.set_ylim(-100, 150)

# =========================================
# AREA-WEIGHTED LATITUDE X-AXIS
# =========================================

tick_lats = np.array([
    -90,
    -60,
    -30,
    0,
    30,
    60,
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

# Axis titles
ax.set_xlabel("Latitude", fontsize=12)
ax.set_ylabel("Cost Change vs. Diesel-Only (%)", fontsize=12)

# Tick labels and marks
ax.tick_params(
    axis="both",
    which="major",
    labelsize=12,
    length=3.5,
    width=1.5
)

# X-axis tick rotation
plt.setp(
    ax.get_xticklabels(),
    rotation=45,
    ha="center"
)

# Axis borders
for spine in ax.spines.values():
    spine.set_linewidth(1.5)

# Line widths
for line in ax.lines:
    if line.get_label() == "Diesel Cost":
        line.set_linewidth(2.2)


# Legend to the right of the plot
legend = ax.legend(
    loc="center left",
    bbox_to_anchor=(1.05, 0.5),
    fontsize=12,
    frameon=False,
    ncol=1,
    handlelength=2.5,
    handletextpad=0.8,
    labelspacing=1.2,
    reverse = True
)

plt.tight_layout()

output_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\percent_change_vs_diesel_latitude_2.png"

plt.savefig(
    output_path,
    dpi=900,
    bbox_inches="tight"
)

plt.show()