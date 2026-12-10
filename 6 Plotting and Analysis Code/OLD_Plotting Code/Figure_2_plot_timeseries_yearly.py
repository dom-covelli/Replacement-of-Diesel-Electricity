import os
import pickle
import matplotlib.colors as mcolors
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np


# =====================================================
# USER CONFIGURATION
# =====================================================

cases = [
    {
        "filepath": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Fig 2 Specific Locations\45S_171E.pickle",
        "label": "45°S, 171°E",
        "outfile": "dispatch_45S_171E.png"
    },
    {
        "filepath": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Fig 2 Specific Locations\0_20E.pickle",
        "label": "0°, 20°E",
        "outfile": "dispatch_0_20E.png"
    },
    {
        "filepath": r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Fig 2 Specific Locations\60N_155W.pickle",
        "label": "60°N, 155°W",
        "outfile": "dispatch_60N_155W.png"
    },
]

output_directory = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\Fig 2 Specific Locations"

def pastelize(color, amount=0.5):
    """
    amount=0 → original color
    amount=1 → white
    """
    c = np.array(mcolors.to_rgb(color))
    return tuple(c + (1 - c) * amount)

WIND_COLOR = pastelize("blue", 0.2)
SOLAR_COLOR = pastelize("orange", 0.2)
BATTERY_C_COLOR = pastelize("hotpink", 0.2)
BATTERY_D_COLOR = pastelize("purple", 0.2)
OIL_OPEX_COLOR = pastelize("dimgray", 0.2)
OIL_CAPEX_COLOR = pastelize("black", 0.2)

colors = {
    "wind": WIND_COLOR,
    "solar": SOLAR_COLOR,
    "battery_charge": BATTERY_C_COLOR,
    "battery_discharge": BATTERY_D_COLOR,
    "oil": OIL_OPEX_COLOR,
    "demand": "black",
}




rolling_window = "7d"

year = 2015
start = pd.Timestamp(f"{year}-01-01")
end   = pd.Timestamp(f"{year+1}-01-01")

demand_level = 1.0

# =====================================================
# LOOP THROUGH CASES
# =====================================================

for case in cases:

    with open(case["filepath"], "rb") as f:
        data = pickle.load(f)

    df = data["time results"].copy()
    df.index = pd.to_datetime(df.index)
    df = df.sort_index()

    df_year = df[(df.index >= start) & (df.index < end)]
    df_sm = df_year.rolling(rolling_window, center=True).mean()

    t = df_sm.index

    # Pull series and clip tiny negatives from smoothing if needed
    wind = df_sm["onwind dispatch"].fillna(0).clip(lower=0)
    solar = df_sm["solar-utility dispatch"].fillna(0).clip(lower=0)
    batt_dis = df_sm["battery discharged"].fillna(0).clip(lower=0)
    oil = df_sm["oil dispatch"].fillna(0).clip(lower=0) if "oil dispatch" in df_sm.columns else pd.Series(0, index=t)
    batt_chg = df_sm["battery charged"].fillna(0).clip(lower=0) if "battery charged" in df_sm.columns else pd.Series(0, index=t)

    # Positive stacked dispatch
    y0 = solar
    y1 = y0 + wind
    y2 = y1 + batt_dis
    y3 = y2 + oil

    # ---- square figure ----
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.tick_params(axis='both', labelsize=32, length=5)

    # Positive stacks
    ax.fill_between(
        t, 0, y0,
        color=colors["solar"],
        label="Solar"
    )
    
    ax.fill_between(
        t, y0, y1,
        color=colors["wind"],
        label="Wind"
    )

    ax.fill_between(
        t, y1, y2,
        color=colors["battery_discharge"],
        label="Battery Discharged"
    )

    if (oil > 0).any():
        ax.fill_between(
            t, y2, y3,
            color=colors["oil"],
            label="Oil"
        )

    # Negative battery charging below zero
    if (batt_chg > 0).any():
        ax.fill_between(
            t, 0, -batt_chg,
            color=colors["battery_charge"],
            label="Battery Charged"
        )

    # Demand line
    ax.plot(
        t,
        [demand_level] * len(t),
        "--",
        color=colors["demand"],
        linewidth=1.5,
        label="Demand"
    )

    #ax.set_title(case["label"], fontsize=14, fontweight="bold")
    ax.set_ylabel("Dispatch (kW)", fontsize=32)
    ax.set_ylim(-0.75, 1.85)
    ax.set_yticks([-0.5, 0.0, 0.5, 1.0, 1.5])
    ax.set_yticklabels(["-0.5", "0.0", "0.5", "1.0", "1.5"])
    ax.tick_params(axis="both", length=5, width=2)

    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 3, 5, 7, 9, 11]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.tick_params(axis="x", rotation=45)
    '''
    handles, labels = ax.get_legend_handles_labels()

    # Desired legend order
    order = [ "Demand", "Oil", "Battery Discharged", "Wind", "Solar", "Battery Charged"]
    
    ordered_handles = []
    ordered_labels = []
    
    for name in order:
        for h, l in zip(handles, labels):
            if l == name:
                ordered_handles.append(h)
                ordered_labels.append(l)
    
    ax.legend(ordered_handles, ordered_labels, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1), fontsize=32)
    
    '''
    for spine in ax.spines.values():
        spine.set_linewidth(2) 

    plt.tight_layout()

    outfile = os.path.join(output_directory, case["outfile"])
    plt.savefig(outfile, dpi=600, bbox_inches="tight")
    plt.show()
    plt.close()

print("Finished generating three stacked square dispatch plots.")