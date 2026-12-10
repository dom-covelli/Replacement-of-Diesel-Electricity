# PyPSA Model Inputs and Execution Scripts

## 1. Folder Contents

This folder contains the Excel input templates, SLURM submission scripts, and execution scripts used to perform the PyPSA optimizations for the technology and cost scenarios evaluated in this study.

The Python environments, capacity factor extraction procedures, and PyPSA model implementation are documented in Folders 1, 2, and 3, respectively.

## 2. Technology Configurations

| Subdirectory | Technology configuration |
| --- | --- |
| `all_techs` | Solar, wind, battery, diesel, and carbon price (WSBD+C) |
| `no_CoC` | Solar, wind, battery, and diesel (WSBD) |
| `WSB` | Solar, wind, and battery |
| `SB` | Solar and battery |
| `SBD` | Solar, battery, and diesel |
| `SD` | Solar and diesel |
| `Individual Locations` | Representative individual-location and country-specific demand simulations |

The letters `L`, `M`, and `H` in the filenames denote low, medium, and high cost parameter sets, respectively. The active components and cost parameters in each Excel input template define the modeled configuration.

## 3. Input Templates and Model Execution

The Excel (`.xlsx`) input templates specify the technologies, cost parameters, simulation period, electricity demand, and other model inputs for each scenario. Simulations were performed using hourly data for 2015–2019.

The submission scripts (`submit_*.sh`) submit SLURM job arrays for the corresponding scenarios. The execution scripts (`run_*.sh`) create temporary, location-specific copies of the Excel templates, update the output filename and applicable capacity factor filenames, and execute `HPC_run_pypsa.py` from Folder 3.

Depending on the script, locations are assigned to array tasks either by latitude bands or by reading a CSV file containing latitude-longitude coordinates.

Before submitting jobs, configure the cluster-specific paths, Conda environment, input files, output directories, and SLURM resource allocations as needed. A valid Gurobi license is required. Refer to Folder 2 for the capacity factor indexing conventions.

## 4. Geographic Grids

The global analyses presented in the main text use a 1° × 1° latitude-longitude grid. The supplementary analyses of systems without wind generation use a 5° × 5° grid. Only one location is evaluated at each pole.

| Grid spacing | Number of unique locations | Location list |
| --- | ---: | --- |
| 1° × 1° | 64,442 | `missing_files.csv` |
| 5° × 5° | 2,522 | `missing_locations_no_wind.csv` |

Both supplied CSV files contain the complete corresponding geographic grid and can be used as starting location lists for CSV-based execution scripts. Adjust the location-list filenames or paths in the submission scripts as needed.

## 5. Identifying and Rerunning Missing Locations

The following Python scripts were used to identify locations without matching output filenames after incomplete HPC jobs:

- `missing_files.py`: Checks the 1° × 1° grid.
- `missing_locations_no_wind.py`: Checks the 5° × 5° grid.

Modify the directory and output CSV path in these scripts to correspond to the scenario being checked. The resulting CSV files can be used with the appropriate CSV-based execution scripts to rerun missing locations. Output files should also be checked for completeness and successful optimization.

## 6. Individual Locations

The `Individual Locations` subdirectory contains input and output files for the representative locations presented in Figure 1 and the country-specific electricity demand analysis presented in Section S5 and Table S2 of the Supplementary Information. These simulations were executed manually rather than through SLURM job arrays and use correctly indexed capacity factor data that do not require a subsequent 180° longitude correction.
