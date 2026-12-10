from pathlib import Path
from io import StringIO
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Change this folder if needed. Original files are never overwritten.
folder = Path(r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\2nd submission\Zenodo_Second_Submission\4 PyPSA Run Files\Individual Locations\SI Countries")

# Source demand is in local standard time, not UTC.
# Norway uses a fixed UTC+1 offset; DST is not separately corrected.
countries = {
    "Norway": ("Norway_demand.csv", 1),
    "Saudi Arabia": ("Saudi_Arabia_demand.csv", 3),
    "Singapore": ("Singapore_demand.csv", 8),
}

START = pd.Timestamp("2015-01-01 00:00")
END = pd.Timestamp("2019-12-31 23:00")
DEMAND = "demand (MW)"


def main(folder=folder):
    profiles = {}
    outputs = []
    for country, (filename, offset) in countries.items():
        path = folder / filename
        # Preserve PyPSA's comment lines, BEGIN_DATA marker, and header.
        lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
        header_idx = next(i for i, line in enumerate(lines)
                          if line.strip().lower().startswith("year,month,day,hour,"))
        prefix = "".join(lines[:header_idx])
        df = pd.read_csv(StringIO("".join(lines[header_idx:])), float_precision="round_trip")
        expected = ["year", "month", "day", "hour", DEMAND]
        if list(df.columns) != expected:
            raise ValueError(f"Unexpected columns in {filename}: {list(df.columns)}")
        if not df["hour"].between(1, 24).all():
            raise ValueError(f"Invalid hour numbering in {filename}")
        # PyPSA interprets hour 1 as 00:00 and hour 24 as 23:00.
        timestamps = pd.to_datetime(df[["year", "month", "day"]]) + pd.to_timedelta(df["hour"] - 1, unit="h")
        if not pd.DatetimeIndex(timestamps).equals(pd.date_range(timestamps.iloc[0], timestamps.iloc[-1], freq="h")):
            raise ValueError(f"Missing, duplicate, or unordered timestamps in {filename}")
        study = timestamps.between(START, END)
        if study.sum() != 43824:
            raise ValueError(f"Expected 43,824 study hours in {filename}")
        original = pd.to_numeric(df[DEMAND], errors="raise")
        valid = original.notna().to_numpy()
        if not np.isfinite(original[valid]).all() or (original[valid] < 0).any():
            raise ValueError(f"Invalid demand values in {filename}")
        if not valid[study.to_numpy()].all():
            raise ValueError(f"Missing study-period demand in {filename}")

        # Shift the entire contiguous populated block, not the blank rows.
        # Negative roll: local 08:00 in Singapore becomes UTC 00:00.
        idx = np.flatnonzero(valid)
        if not np.all(np.diff(idx) == 1):
            raise ValueError(f"Noncontiguous populated demand in {filename}")
        shifted = original.copy()
        shifted.iloc[idx] = np.roll(original.iloc[idx].to_numpy(), -offset)
        assert np.array_equal(np.sort(original.iloc[idx]), np.sort(shifted.iloc[idx]))
        assert shifted.isna().equals(original.isna())

        # Compare hourly profiles on identical study dates. Normalize to
        # the original study-period mean, so both curves use the same scale.
        mean_load = original[study].mean()
        if mean_load <= 0:
            raise ValueError(f"Nonpositive mean demand in {filename}")
        hours = timestamps[study].dt.hour
        before = original[study].groupby(hours).mean().reindex(range(24)) / mean_load
        after = shifted[study].groupby(hours).mean().reindex(range(24)) / mean_load
        profiles[country] = (before, after, offset)
        print(f"\n{country}: UTC+{offset}, shift = {-offset} h")
        print(f"  Original minimum (local): {before.idxmin():02d}:00")
        print(f"  Shifted minimum (UTC):    {after.idxmin():02d}:00")
        print(f"  Shifted minimum in local standard time: {(after.idxmin() + offset) % 24:02d}:00")
        print(f"  Study-period mean before: {mean_load:.8f} MW")
        print(f"  Study-period mean after:  {shifted[study].mean():.8f} MW")
        print(f"  Total populated hours: {valid.sum():,}")
        df[DEMAND] = shifted
        out = path.with_name(path.stem + "_UTC.csv")
        outputs.append((out, prefix, df))

    # Write only after all three inputs pass validation.
    for out, prefix, df in outputs:
        with out.open("w", encoding="utf-8-sig", newline="") as f:
            f.write(prefix)
            df.to_csv(f, index=False, lineterminator="\n")
        print(f"Saved: {out}")

    fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharey=True)
    for country, (before, after, offset) in profiles.items():
        line, = axes[0].plot(before.index, before, marker="o", markersize=3, label=country)
        axes[1].plot(after.index, after, marker="o", markersize=3, color=line.get_color(), label=country)
        axes[0].scatter(before.idxmin(), before.min(), color=line.get_color(), s=65, zorder=4)
        axes[1].scatter(after.idxmin(), after.min(), color=line.get_color(), s=65, zorder=4)
    for ax, title, xlabel in zip(axes,
            ["Original demand (local standard time)", "Demand shifted to UTC"],
            ["Hour of day (local)", "Hour of day (UTC)"]):
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Normalized mean demand")
        ax.set_xticks(range(0, 24, 2))
        ax.set_xlim(0, 23)
        ax.axhline(1, linestyle="--", color="gray", linewidth=0.8)
        ax.grid(alpha=0.25)
        ax.legend()
    fig.tight_layout()
    fig.savefig(folder / "country_demand_local_vs_UTC.png", dpi=300, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()
