import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter

# -------------------------------
# User adjustable parameters
# -------------------------------
row_label_offset = -0.4
col_title_pad = 18

output_path = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Plots\9_plot_fig_flipped_sine_lat_percent.png"

# Diesel reference lines by column
diesel_lines = {
    0: 0.2155097,   # Low diesel
    1: 0.4169778,   # Middle diesel
    2: 0.6184459    # High diesel
}

# -------------------------------
# File paths
# -------------------------------
# WSB only
H_wsb_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_H_wsb.csv"
M_wsb_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_M_wsb.csv"
L_wsb_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\wsb\Output csvs\latitude_averages_L_wsb.csv"

# All techs = s,w,b,d,coc
all_H_wsb_H_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_H_wsb_H_d.csv"
all_H_wsb_M_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_H_wsb_M_d.csv"
all_H_wsb_L_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_H_wsb_L_d.csv"

all_M_wsb_H_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_M_wsb_H_d.csv"
all_M_wsb_M_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_M_wsb_M_d.csv"
all_M_wsb_L_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_M_wsb_L_d.csv"

all_L_wsb_H_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_L_wsb_H_d.csv"
all_L_wsb_M_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_L_wsb_M_d.csv"
all_L_wsb_L_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\all techs\Output csvs\latitude_averages_all_L_wsb_L_d.csv"

# noCoC = s,w,b,d
noCoC_H_wsb_H_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_H_wsb_H_d.csv"
noCoC_H_wsb_M_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_H_wsb_M_d.csv"
noCoC_H_wsb_L_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_H_wsb_L_d.csv"

noCoC_M_wsb_H_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_H_d.csv"
noCoC_M_wsb_M_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_M_d.csv"
noCoC_M_wsb_L_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_M_wsb_L_d.csv"

noCoC_L_wsb_H_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_L_wsb_H_d.csv"
noCoC_L_wsb_M_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_L_wsb_M_d.csv"
noCoC_L_wsb_L_d_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Aggregating Results to csv\noCoC\Output csvs\latitude_averages_noCoC_L_wsb_L_d.csv"

# -------------------------------
# Helper functions
# -------------------------------
def safe_read_csv(path):
    if path is None or not os.path.exists(path):
        return None
    try:
        df = pd.read_csv(path)
        df.columns = df.columns.str.strip()
        return df
    except Exception as e:
        print(f"Could not read: {path}")
        print(f"Reason: {e}")
        return None

def get_latitude_profile(df, value_col="avg_system_cost_per_h", latitudes=None):
    if latitudes is None:
        latitudes = list(range(-90, 91, 10))

    if df is None:
        return None

    needed = {"latitude", value_col}
    if not needed.issubset(df.columns):
        print(f"Missing required columns. Needed {needed}, found {set(df.columns)}")
        return None

    tmp = df.copy()
    tmp["latitude"] = pd.to_numeric(tmp["latitude"], errors="coerce")
    tmp[value_col] = pd.to_numeric(tmp[value_col], errors="coerce")

    grouped = (
        tmp.groupby("latitude", as_index=True)[value_col]
        .mean()
        .reindex(latitudes)
    )

    return grouped.tolist()

# -------------------------------
# Preload all CSVs
# -------------------------------
all_paths = [
    H_wsb_csv, M_wsb_csv, L_wsb_csv,

    all_H_wsb_H_d_csv, all_H_wsb_M_d_csv, all_H_wsb_L_d_csv,
    all_M_wsb_H_d_csv, all_M_wsb_M_d_csv, all_M_wsb_L_d_csv,
    all_L_wsb_H_d_csv, all_L_wsb_M_d_csv, all_L_wsb_L_d_csv,

    noCoC_H_wsb_H_d_csv, noCoC_H_wsb_M_d_csv, noCoC_H_wsb_L_d_csv,
    noCoC_M_wsb_H_d_csv, noCoC_M_wsb_M_d_csv, noCoC_M_wsb_L_d_csv,
    noCoC_L_wsb_H_d_csv, noCoC_L_wsb_M_d_csv, noCoC_L_wsb_L_d_csv
]

df_cache = {path: safe_read_csv(path) for path in all_paths}

# -------------------------------
# Latitude axis
# -------------------------------
latitudes = list(range(-90, 91, 10))

# -------------------------------
# Line styles for technology case
# -------------------------------
case_styles = {
    "SWBD": {
        "color": "blue",
        "color": "blue",
        "linestyle": "-",
        "linewidth": 2.2,
        "label": "Solar, Wind, Battery, Diesel"
    },
    "SWBDCoC": {
        "color": "black",
        "linestyle": "-",
        "linewidth": 2.2,
        "label": "Solar, Wind, Battery, Diesel, CoC"
    },
    "SWB": {
        "color": "red",
        "linestyle": "-",
        "linewidth": 2.2,
        "label": "Solar, Wind, Battery"
    },
}

# -------------------------------
# Plot mapping
# Rows = WSB cost parameter
# Cols = diesel cost parameter
# Lines within each plot = technology case
# -------------------------------
plot_map = {
    # Row 0 = Low WSB
    (0, 0): {
        "SWBD":    noCoC_L_wsb_L_d_csv,
        "SWBDCoC": all_L_wsb_L_d_csv,
        "SWB":     L_wsb_csv,
    },
    (0, 1): {
        "SWBD":    noCoC_L_wsb_M_d_csv,
        "SWBDCoC": all_L_wsb_M_d_csv,
        "SWB":     L_wsb_csv,
    },
    (0, 2): {
        "SWBD":    noCoC_L_wsb_H_d_csv,
        "SWBDCoC": all_L_wsb_H_d_csv,
        "SWB":     L_wsb_csv,
    },

    # Row 1 = Mid WSB
    (1, 0): {
        "SWBD":    noCoC_M_wsb_L_d_csv,
        "SWBDCoC": all_M_wsb_L_d_csv,
        "SWB":     M_wsb_csv,
    },
    (1, 1): {
        "SWBD":    noCoC_M_wsb_M_d_csv,
        "SWBDCoC": all_M_wsb_M_d_csv,
        "SWB":     M_wsb_csv,
    },
    (1, 2): {
        "SWBD":    noCoC_M_wsb_H_d_csv,
        "SWBDCoC": all_M_wsb_H_d_csv,
        "SWB":     M_wsb_csv,
    },

    # Row 2 = High WSB
    (2, 0): {
        "SWBD":    noCoC_H_wsb_L_d_csv,
        "SWBDCoC": all_H_wsb_L_d_csv,
        "SWB":     H_wsb_csv,
    },
    (2, 1): {
        "SWBD":    noCoC_H_wsb_M_d_csv,
        "SWBDCoC": all_H_wsb_M_d_csv,
        "SWB":     H_wsb_csv,
    },
    (2, 2): {
        "SWBD":    noCoC_H_wsb_H_d_csv,
        "SWBDCoC": all_H_wsb_H_d_csv,
        "SWB":     H_wsb_csv,
    },
}

# -------------------------------
# Figure
# -------------------------------
fig, axes = plt.subplots(
    3, 3,
    figsize=(14, 12),
    sharex=True,
    sharey=True,
    gridspec_kw={"hspace": 0.25, "wspace": 0.25}
)

# -------------------------------
# Common sine-latitude tick settings
# -------------------------------
tick_lats = np.array([-90, -60, -30, 0, 30, 60, 90])
tick_positions = np.sin(np.radians(tick_lats))

# -------------------------------
# Plot
# -------------------------------
for i in range(3):
    for j in range(3):
        ax = axes[i, j]

        for spine in ax.spines.values():
            spine.set_linewidth(1.5)
            spine.set_zorder(10)

        # Logarithmic y-axis: system cost as percent of diesel-only cost
        ax.set_yscale("log")

        yticks = [10, 100, 1000]
        ax.yaxis.set_major_locator(FixedLocator(yticks))
        ax.yaxis.set_major_formatter(
            FuncFormatter(lambda value, position: f"{value:g}%")
        )
        '''
                # Additional unlabeled ticks
        minor_yticks = [
            30, 40,
            60, 70, 80, 90,
            300, 400,
            600, 700, 800, 900
        ]
        
        ax.yaxis.set_minor_locator(FixedLocator(minor_yticks))
        ax.yaxis.set_minor_formatter(
            FuncFormatter(lambda value, position: "")
        )
        '''
        ax.tick_params(
            axis="y",
            which="major",
            width=1.5,
            length=3.5,
            labelsize=12
        )
        
        ax.tick_params(
            axis="y",
            which="minor",
            width=1.5,
            length=3.5
        )
        
        ax.tick_params(
            axis="x",
            which="major",
            width=1.5,
            length=3.5,
            labelsize=12
        )
        
        ax.set_ylim(10, 1000)
        ax.set_xlim(-1, 1)

        diesel = diesel_lines[j]

        for case_name, csv_path in plot_map[(i, j)].items():
            df = df_cache.get(csv_path, None)
            yvals = get_latitude_profile(
                df,
                value_col="avg_system_cost_per_h",
                latitudes=latitudes
            )

            if yvals is None or sum(pd.notna(y) for y in yvals) < 2:
                continue

            # Convert system cost to percent of the diesel-only cost
            # used for this subplot's column.
            y = [
                np.nan if pd.isna(value) else 100 * value / diesel
                for value in yvals
            ]

            # Keep the existing sine-weighted latitude x-axis.
            x_plot = np.sin(np.radians(latitudes))
            style = case_styles[case_name]

            # Plot the complete line at full opacity.
            ax.plot(
                x_plot,
                y,
                color=style["color"],
                linestyle=style["linestyle"],
                linewidth=style["linewidth"],
                label=style["label"]
            )

        # Diesel-only reference is 100% in every subplot.
        ax.axhline(
            y=100,
            color="gray",
            linestyle="-",
            linewidth=2.5,
            zorder=5
        )

        ax.set_xticks(tick_positions)
        ax.set_xticklabels([f"{d}°" for d in tick_lats], rotation=45, ha='center', fontsize=12)

        if j == 0:
            ax.set_ylabel("Cost vs. Diesel-Only System", fontsize=12)
        else:
            ax.tick_params(labelleft=False)

        if i == 2:
            ax.set_xlabel("Latitude", fontsize=12)

# -------------------------------
# Titles and row labels
# -------------------------------
col_titles = ["Low-Cost Diesel", "Middle-Cost Diesel", "High-Cost Diesel"]
for ax, title in zip(axes[0], col_titles):
    ax.set_title(title, fontsize=14, pad=col_title_pad)

row_labels = [
    "Low-Cost\nSolar, Wind, Battery",
    "Middle-Cost\nSolar, Wind, Battery",
    "High-Cost\nSolar, Wind, Battery"
]
for ax, label in zip(axes[:, 0], row_labels):
    ax.text(
        row_label_offset, 0.5, label,
        transform=ax.transAxes,
        rotation=90,
        va="center",
        ha="center",
        fontsize=13,
    )

# -------------------------------
# Legend
# -------------------------------
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(
    handles, labels,
    loc="upper center",
    bbox_to_anchor=(0.5, 0.98),
    ncol=4,
    frameon=False,
    fontsize=11
)

# -------------------------------
# Save and show
# -------------------------------
fig.canvas.draw()
plt.savefig(output_path, dpi=900, bbox_inches="tight")
plt.show()