
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter

# =========================================
# FILE PATHS
# =========================================

paths = {
    "Solar, Wind, Battery, Diesel": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_M_d.csv",
    "Solar, Wind, Battery": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_M_wsb.csv",
}

diesel_cost = 0.41697782  # $/kWh
diesel_percent = 0.0

# =========================================
# LINE STYLES AND COST INCREASES
# =========================================

styles = {
    "Solar, Wind, Battery, Diesel": {
        "color": "blue",
        "linewidth": 2.2,
        "increase": 1.05,
        "label": "Solar, Wind, Battery,\nDiesel"
    },
    "Solar, Wind, Battery": {
        "color": "green",
        "linewidth": 2.2,
        "increase": 1.20,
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

    # Baseline cost relative to diesel
    df["percent_baseline"] = (
        df["avg_system_cost_per_h"] / diesel_cost - 1
    ) * 100

    # Increased cost relative to diesel
    df["percent_increased"] = (
        df["avg_system_cost_per_h"]
        * styles[name]["increase"]
        / diesel_cost - 1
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

    # Baseline: solid line
    ax.plot(
        weighted_latitude,
        df["percent_baseline"].to_numpy(),
        linestyle="-",
        color=styles[name]["color"],
        linewidth=styles[name]["linewidth"],
        label=styles[name]["label"] + " (Baseline)"
    )

    # Increased cost: dashed line
    increase_percent = (
        styles[name]["increase"] - 1
    ) * 100

    ax.plot(
        weighted_latitude,
        df["percent_increased"].to_numpy(),
        linestyle="--",
        color=styles[name]["color"],
        linewidth=styles[name]["linewidth"],
        label=(
            styles[name]["label"]
            + f" (+{increase_percent:.0f}%)"
        )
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

# =========================================
# SAVE FIGURE
# =========================================

output_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\percent_change_vs_diesel_latitude_baseline_and_sensitivity.png"

plt.savefig(
    output_path,
    dpi=900,
    bbox_inches="tight"
)

plt.show()


# =========================================
# FIND COST-PARITY LATITUDES
# =========================================

def find_intersections(latitudes, costs, diesel_cost):

    differences = costs - diesel_cost
    intersections = []

    for i in range(len(latitudes) - 1):

        lat1 = latitudes[i]
        lat2 = latitudes[i + 1]

        diff1 = differences[i]
        diff2 = differences[i + 1]

        # Exact intersection
        if np.isclose(diff1, 0, atol=1e-12, rtol=0):
            intersections.append(lat1)

        # Intersection between adjacent latitudes
        elif diff1 * diff2 < 0:

            # Linear interpolation
            fraction = -diff1 / (diff2 - diff1)

            intersection_lat = (
                lat1 + fraction * (lat2 - lat1)
            )

            intersections.append(intersection_lat)

    # Check final latitude
    if np.isclose(differences[-1], 0, atol=1e-12, rtol=0):
        intersections.append(latitudes[-1])

    return sorted(set(np.round(intersections, 6)))


# =========================================
# COST INCREASE SCENARIOS
# =========================================

scenarios = {
    "Solar, Wind, Battery": [0, 10, 20],
    "Solar, Wind, Battery, Diesel": [0, 5]
}

# =========================================
# CALCULATE AND PRINT RESULTS
# =========================================

print("\n=== COST-PARITY LATITUDE ANALYSIS ===")

for name, increases in scenarios.items():

    df = data[name]

    latitudes = df["latitude"].to_numpy()
    baseline_costs = df["avg_system_cost_per_h"].to_numpy()

    print(f"\n{name}")
    print("-" * 55)

    for increase in increases:

        adjusted_costs = (
            baseline_costs * (1 + increase / 100)
        )
        
        # =========================================
        # VERIFY COST ADJUSTMENTS
        # =========================================
        
        check_latitudes = [-60, -30, 0, 30, 60]
        
        print(f"\n  Cost verification (+{increase}%):")
        print(
            f"  {'Latitude':>10} "
            f"{'Original ($/kWh)':>20} "
            f"{'Adjusted ($/kWh)':>20} "
            f"{'Change (%)':>12}"
        )
        
        for check_lat in check_latitudes:
        
            indices = np.where(latitudes == check_lat)[0]
        
            if len(indices) == 0:
                continue
        
            idx = indices[0]
        
            original = baseline_costs[idx]
            adjusted = adjusted_costs[idx]
        
            actual_change = (
                (adjusted / original - 1) * 100
                if original != 0 else np.nan
            )
        
            print(
                f"  {check_lat:>+10.0f} "
                f"{original:>20.6f} "
                f"{adjusted:>20.6f} "
                f"{actual_change:>12.2f}"
            )



        intersections = find_intersections(
            latitudes,
            adjusted_costs,
            diesel_cost
        )

        north = [lat for lat in intersections if lat > 0]
        south = [lat for lat in intersections if lat < 0]
        equator = [lat for lat in intersections if lat == 0]

        north_text = (
            ", ".join(f"{lat:.2f}°N" for lat in north)
            if north else "No intersection"
        )

        south_text = (
            ", ".join(f"{abs(lat):.2f}°S" for lat in south)
            if south else "No intersection"
        )

        print(f"\nCost increase: +{increase}%")
        print(f"  Northern Hemisphere: {north_text}")
        print(f"  Southern Hemisphere: {south_text}")

        if equator:
            print("  Equator: 0.00°")
