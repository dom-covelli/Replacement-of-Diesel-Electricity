# Plotting Code

This folder contains the Python scripts used to generate the figures in the manuscript and Supplementary Information (SI) for *Renewables Cost-effectively Replace Some or All Diesel Generation Nearly Everywhere*. It also includes scripts for a table-of-contents (TOC) graphic that is not used in the current manuscript.

## Main manuscript figures

| Figure | Script | Description |
| --- | --- | --- |
| 1a | `Figure_1_blank cartopy maps.py` | Generates the blank world map for the three representative locations. Location markers, labels, and connecting lines are added separately when assembling the figure. |
| 1b | `Figure_1_Stacked_barplot d fuel and capital costs.py` | Generates the stacked bar plot of system cost contributions for the three representative locations, separating diesel capital and operational expenditures. |
| 1c | `Figure_1_plot_timeseries_yearly.py` | Generates the three dispatch time series for 2015 using a seven-day centered rolling average. Battery charging is displayed below zero. |
| 2a | `Figure_2_noCoC_M_wsb_M_d_global_costs.py` | Global system costs for solar, wind, battery, and diesel systems without carbon pricing (WSBD). |
| 2b | `Figure_2_M_wsb_global_costs.py` | Global system costs for solar, wind, and battery systems (WSB). |
| 2c | `Figure_2_noCoC_M_wsb_M_d_global_costs_vs_d.py` | Global WSBD system costs relative to diesel-only costs. |
| 2d | `Figure_2_M_wsb_global_costs_vs_d.py` | Global WSB system costs relative to diesel-only costs. |
| 3a | `Figure_3_all_M_wsb_M_d_global_costs.py` | Global system costs for solar, wind, battery, and diesel systems with a carbon price representing remote direct air capture (WSBDC). |
| 3b | `Figure_3_all_M_wsb_M_d_global_costs_vs_d.py` | Global WSBDC system costs relative to diesel-only costs without carbon pricing. |
| 4 | `Figure_4_avg_cost_each_scen_each_lat.py` | Percentage differences in latitude-averaged costs of WSB, WSBD, and WSBDC systems relative to diesel-only costs under medium cost assumptions. |
| 5 | `Figure_5_avg_cost_9_plots.py` | Nine-panel comparison of latitude-averaged system costs relative to diesel-only costs across low, medium, and high renewable/battery and diesel cost assumptions. |

## Supplementary figures

| Figure | Script | Description |
| --- | --- | --- |
| S1 | `Figure_S1_plot_avg_solar_2015-2019_EE.py` | Global average solar capacity factors over 2015–2019. |
| S1 | `Figure_S1_plot_avg_wind_2015-2019_EE.py` | Global average wind capacity factors over 2015–2019. |
| S2 | `Figure_S2_run_XGBoost.py` | Trains the XGBoost model and generates the SHAP summary plot and gain-based feature importance plot. The same analysis is described in the XGBoost folder of this repository. |
| S3a | `Figure_S3_noCoC_M_wsb_M_d_stacked_line_plots_sine_x.py` | Technology cost contributions for WSBD systems without carbon pricing. |
| S3b | `Figure_S3_all_M_wsb_M_d_stacked_line_plots_sine_x.py` | Technology and carbon removal cost contributions for WSBDC systems. |
| S3c | `Figure_S3_M_wsb_stacked_line_plots_sine_x.py` | Technology cost contributions for WSB systems. |
| S4a | `Figure_S4_M_sbd_global_costs_plot.py` | Global system costs for solar, battery, and diesel systems (SBD). |
| S4b | `Figure_S4_M_sd_global_costs_plot.py` | Global system costs for solar and diesel systems (SD). |
| S4c | `Figure_S4_M_sb_global_costs_plot.py` | Global system costs for solar and battery systems (SB). |
| S5a | `Figure_S5_M_sbd_global_costs_vs_d_plot.py` | Global SBD system costs relative to diesel-only costs. |
| S5b | `Figure_S5_M_sd_global_costs_vs_d_plot.py` | Global SD system costs relative to diesel-only costs. |
| S5c | `Figure_S5_M_sb_global_costs_vs_d_plot.py` | Global SB system costs relative to diesel-only costs. |
| S6 | `Figure_S6_no wind nine plots.py` | Nine-panel comparison of latitude-averaged SB, SD, and SBD system costs relative to diesel-only costs across technology cost assumptions. |
| S7 | `Figure_S7_Plot country level demand data by day.py` | Normalized daily average electricity demand for Singapore (a), Saudi Arabia (b), and Norway (c). |
| S8 | `Figure_S8_Cost_increase_sensitivity.py` | Sensitivity of latitude-averaged system cost competitiveness to the electricity demand assumption. Plots baseline and increased system costs and calculates cost-parity latitudes. |
| S9 | No Python script | Schematic of the PyPSA model, created in Adobe Illustrator. |

## TOC graphic (currently unused)

The following scripts generate global maps of system costs relative to diesel-only generation under medium cost assumptions, using the Equal Earth projection:

- `TOC_Graphic_noCoC_M_wsb_M_d system costs EE.py`
- `TOC_Graphic_M_wsb system costs EE.py`
- `TOC_Graphic_all_M_wsb_M_d system costs EE.py`

## Input data

- **Figure 1:** PyPSA output pickle files for 0°, 20°E; 45°S, 171°E; and 60°N, 155°W, from the individual-location simulations in Folder 4. Use results generated with the correct longitude indexing.
- **Figures 2–5, S3–S6, and S8, and the TOC graphic:** Aggregated system cost grids (`system_cost_grid_*.csv`) and latitude averages (`latitude_averages_*.csv`) from Folder 5 (`Output Aggregate CSVs`).
- **Figure S1:** Average solar and wind capacity factor grids generated in Folder 5 for 2015–2019. Match the input paths to the archived filenames (the aggregation scripts use `average_scf_grid_5yr.csv` and `average_wcf_grid_5yr.csv`). The plotting scripts do not perform additional time filtering.
- **Figure S2:** `cost_prediction_inputs.csv` from the XGBoost analysis folder. Refer to that folder's README for data preparation and model details.
- **Figure S7:** Hourly country-level electricity demand data from Toktarova et al. (https://doi.org/10.1016/j.ijepes.2019.03.055), contained in that paper's Supplementary Data file 6 (`1-s2.0-S0142061518336196-mmc6.csv`). Daily averages are normalized by the annual average for each country.