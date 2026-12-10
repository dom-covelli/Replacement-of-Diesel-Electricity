# Individual Locations

This folder contains the PyPSA input and output files for the three representative locations in Figure 1 and the country-specific electricity demand analysis in Section S5 (Table S2). All cases use medium-cost technology parameters.

The input capacity factor data and optimization results use the corrected geographic indexing and **do not require a 180° longitude shift**.

The capacity factor input directory used on the HPC was:

`/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems/clab_pypsa/ERA_5_Capacity_Factors/All_CFs_new_correct_index`

Update this path for your local environment. The country-specific demand profiles were repeated annually over 2015–2019, with February 28 duplicated for February 29 in 2016.

## SI Countries: Demand Profiles and UTC Alignment

The country-specific demand data were obtained from Toktarova et al. ([DOI: 10.1016/j.ijepes.2019.03.055](https://doi.org/10.1016/j.ijepes.2019.03.055), Supplementary Data File 6). Based on the diurnal demand patterns, the original profiles were assumed to be referenced to local standard time.

The `SI Countries` subfolder contains the original demand files and the following UTC-aligned demand files used in the updated country-specific PyPSA optimizations:

| Country | Original demand file | UTC-aligned demand file | Circular shift (hours) |
| --- | --- | --- | ---: |
| Norway | `Norway_demand.csv` | `Norway_demand_UTC.csv` | -1 |
| Saudi Arabia | `Saudi_Arabia_demand.csv` | `Saudi_Arabia_demand_UTC.csv` | -3 |
| Singapore | `Singapore_demand.csv` | `Singapore_demand_UTC.csv` | -8 |

The script `align_country_demand_utc.py` circularly shifts the populated hourly demand series using NumPy (`np.roll`) to align demand with the UTC-referenced solar and wind capacity factors. The shift preserves the demand values, timestamp grid, and PyPSA CSV format, including the `BEGIN_DATA` header and hour numbering (1–24). The leap-day profile is inserted before the time-zone shift. Fixed time-zone offsets are applied throughout the series; no separate daylight saving time adjustment is applied for Norway.

The script also generates `country_demand_local_vs_UTC.png`, which compares the original and shifted mean 24-hour demand profiles averaged across all 1,826 days in 2015–2019 and normalized to each country's original mean demand over that period. The original profiles exhibit demand minima during the early morning in local time; the shifted profiles show these minima at the corresponding UTC hours.
