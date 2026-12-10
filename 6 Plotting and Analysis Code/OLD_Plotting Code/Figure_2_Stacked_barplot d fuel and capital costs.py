import os
import re
import pickle
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.colors as mcolors
import matplotlib.font_manager as fm

font = fm.FontProperties()
actual_font = fm.findfont(font)

print("Matplotlib default font file:", actual_font)
print("Matplotlib default font family:", font.get_family())

# =========================================
# USER INPUTS
# =========================================

filepaths = [
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Fig 2 Specific Locations\60N_155W.pickle",
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Fig 2 Specific Locations\45S_171E.pickle",
    r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Fig 2 Specific Locations\0_20E.pickle"
]

# Capital recovery divisor you already use elsewhere
CAPEX_TO_PER_HOUR = 43824
# Replace this if your real value is different

# =========================================
# COLORS
# =========================================

def pastelize(color, amount=0.5):
    """
    amount=0 → original color
    amount=1 → white
    """
    c = np.array(mcolors.to_rgb(color))
    return tuple(c + (1 - c) * amount)

WIND_COLOR = pastelize("blue", 0.2)
SOLAR_COLOR = pastelize("orange", 0.2)
BATTERY_COLOR = pastelize("purple", 0.2)
OIL_OPEX_COLOR = pastelize("dimgray", 0.2)
OIL_CAPEX_COLOR = pastelize("black", 0.2)

# =========================================
# OPTIONAL LABEL PARSER
# =========================================

def pretty_label_from_filename(filepath):
    name = os.path.splitext(os.path.basename(filepath))[0]

    # Handle patterns like 45S_171E, 0_20E, 60N_155W
    parts = name.split("_")
    if len(parts) == 2:
        lat_part, lon_part = parts

        # Latitude
        if lat_part.endswith("N") or lat_part.endswith("S"):
            lat_label = lat_part[:-1] + "°" + lat_part[-1]
        else:
            lat_label = lat_part + "°"

        # Longitude
        if lon_part.endswith("E") or lon_part.endswith("W"):
            lon_label = lon_part[:-1] + "°" + lon_part[-1]
        else:
            lon_label = lon_part + "°"

        return f"{lat_label},\n{lon_label}"

    return name

# =========================================
# READ PICKLES
# =========================================

rows = []

for filepath in filepaths:
    try:
        with open(filepath, "rb") as f:
            data = pickle.load(f)

        component_results = data["component results"]
        case_results = data["case results"]

        system_cost = float(case_results["system cost [$/h]"].iloc[0])

        capex = component_results["Capital Expenditure [$]"]
        opex = component_results["Operational Expenditure [$]"]

        wind_capex = float(capex.get(("Generator", "onwind"), 0.0))
        solar_capex = float(capex.get(("Generator", "solar-utility"), 0.0))
        battery_capex = float(capex.get(("StorageUnit", "battery"), 0.0))
        battery_opex = float(opex.get(("StorageUnit", "battery"), 0.0))

        oil_capex = float(capex.get(("Generator", "oil"), 0.0))
        oil_opex = float(opex.get(("Generator", "oil"), 0.0))

        wind_cost = wind_capex / CAPEX_TO_PER_HOUR
        solar_cost = solar_capex / CAPEX_TO_PER_HOUR
        battery_cost = (battery_capex / CAPEX_TO_PER_HOUR) + (battery_opex / CAPEX_TO_PER_HOUR)
        oil_capex_cost = oil_capex / CAPEX_TO_PER_HOUR
        oil_opex_cost = oil_opex / CAPEX_TO_PER_HOUR

        rows.append({
            "label": pretty_label_from_filename(filepath),
            "system_cost_per_h": system_cost,
            "wind_cost_per_h": wind_cost,
            "solar_cost_per_h": solar_cost,
            "battery_cost_per_h": battery_cost,
            "oil_capex_per_h": oil_capex_cost,
            "oil_opex_per_h": oil_opex_cost
        })

    except Exception as e:
        print(f"Skipping {filepath}: {e}")

df = pd.DataFrame(rows)

# Keep the exact order requested
df["plot_order"] = range(len(df))
df = df.sort_values("plot_order").iloc[::-1].reset_index(drop=True)

print(df)

# =========================================
# STACKED BAR PLOT
# =========================================
x = np.arange(len(df))
bar_width = 0.65

wind = df["wind_cost_per_h"].values
solar = df["solar_cost_per_h"].values
battery = df["battery_cost_per_h"].values
oil_capex = df["oil_capex_per_h"].values
oil_opex = df["oil_opex_per_h"].values
system = df["system_cost_per_h"].values

plt.figure(figsize=(12, 6))

# SOLAR on bottom
plt.bar(x, solar, width=bar_width, color=SOLAR_COLOR, label="Solar",
        edgecolor="black", linewidth=1)

# WIND stacked on solar
plt.bar(x, wind, width=bar_width, bottom=solar, color=WIND_COLOR, label="Wind",
        edgecolor="black", linewidth=1)

# BATTERY above solar + wind
plt.bar(x, battery, width=bar_width, bottom=solar + wind, color=BATTERY_COLOR, label="Battery",
        edgecolor="black", linewidth=1)

# Diesel CAPEX
plt.bar(
    x,
    oil_capex,
    width=bar_width,
    bottom=solar + wind + battery,
    color=OIL_CAPEX_COLOR,
    label="Diesel\nCapex",
    edgecolor="black",
    linewidth=1
)

# Diesel OPEX
plt.bar(
    x,
    oil_opex,
    width=bar_width,
    bottom=solar + wind + battery + oil_capex,
    color=OIL_OPEX_COLOR,
    label="Diesel\nOpex",
    edgecolor="black",
    linewidth=1
)

# Axis formatting
plt.ylim(0, 0.301)

plt.xticks(x, df["label"], fontsize=32)

# Set specific y ticks
plt.yticks([0, 0.1, 0.2, 0.3], fontsize=32)

plt.ylabel("Cost ($/kWh)", fontsize=32, labelpad=10)

# Set tick length
plt.tick_params(axis="both", length=5, width=2)


handles, labels = plt.gca().get_legend_handles_labels()
plt.legend(handles[::-1], labels[::-1], frameon=False, fontsize=32, loc="center left", bbox_to_anchor=(1.02, 0.5))

# Leave space for legend
plt.subplots_adjust(right=0.8)

ax = plt.gca()

for spine in ax.spines.values():
    spine.set_linewidth(2) 

plt.tight_layout()

output_folder = os.path.dirname(filepaths[0])
output_path = os.path.join(output_folder, "cost_breakdown_stacked_bar.png")

plt.savefig(output_path, dpi=600, bbox_inches="tight")
plt.show()
