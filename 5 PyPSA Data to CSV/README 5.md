# 5. PyPSA Data to CSV

This folder contains the scripts used to aggregate the PyPSA optimization results and renewable resource data, along with the aggregated CSV files used to generate the figures in the manuscript and Supporting Information.

## Aggregation scripts

Two types of Python scripts were used to aggregate the PyPSA output pickle files for the different technology and cost scenarios:

- **Latitude averages (`latitude_averages`):** Calculate the average total system cost and individual technology cost contributions at each latitude. The number of locations included in each latitude average is also reported.
- **System cost grids (`system_cost_grid`):** Extract the total system cost at each modeled location and arrange the results in a CSV with longitude as rows and latitude as columns.

The WSB, WSBD (`noCoC`), and WSBDC (`all_techs`) scenarios use a 1° global grid containing 64,442 unique locations. The SB, SBD, and SD scenarios use a 5° global grid containing 2,522 unique locations. Each pole is represented by a single modeled location. The unused polar cells in the cost grids are intentionally empty.

The following scripts aggregate renewable resource data for 2015–2019:

- `low_solar_days_grid.sh` and `low_wind_days_grid.sh`: Calculate the number of solar and wind drought days at each location. A drought day is defined as a day with a mean capacity factor at or below 50% of the corresponding location's mean capacity factor over the analysis period. Locations with a zero mean capacity factor are assigned zero drought days.
- `avg_cfs_solar.py` and `avg_cfs_wind.py`: Calculate the mean solar and wind capacity factors at each location on the global grid.

The scripts contain paths specific to the original computing environment. These paths should be updated as needed before running the scripts.

## Output Aggregate CSVs

The `Output Aggregate CSVs` folder contains the aggregated CSV files used by the plotting scripts, including the system cost grids, latitude averages, average capacity factor grids, and drought-day grids.

## Important: Longitude correction

As explained in Folder 2, the original solar and wind capacity factor extraction scripts used an incorrect longitude indexing convention, resulting in a 180° longitude offset. The system cost grids generated from these original PyPSA optimization outputs were therefore corrected by circularly shifting their data by 180° in longitude while retaining the longitude coordinate labels.

The script `CODE TO SHIFT ALL COST GRID CSV.py` performs this one-time correction. The same code applies the correct 180° longitude shift to both the 1° and 5° grids because the circular shift wraps around the global longitude grid. For the 5° grid, shifting by 180 rows is equivalent to two complete rotations around the globe followed by a 180° rotation.

The system cost grids supplied in `Output Aggregate CSVs` have already been corrected. **Do not apply the correction again.** Latitude averages do not require this correction because shifting longitude does not change the average at a given latitude.

The average capacity factor and drought-day grids supplied in this folder were generated using correctly indexed capacity factor data and were not shifted. Likewise, no longitude correction is needed for new PyPSA output grids generated using correctly indexed capacity factor files.
