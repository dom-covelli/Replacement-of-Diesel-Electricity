# XGBoost Analysis

This folder contains the code, input data, and prediction results for the XGBoost regression analysis described in the manuscript and Section S8 of the Supplementary Information.

## Files

- `Create XGBoost input file.py`: Creates the regression input CSV by combining the average solar and wind capacity factors, number of solar and wind drought days, and optimized system cost at each geographic location. The script requires the corresponding aggregate CSVs generated in Folder 5. System costs are taken from `system_cost_grid_noCoC_M_wsb_M_d.csv`, representing solar, wind, battery storage, and diesel-based generation under middle cost parameters without carbon pricing.
- `run_XGBoost.py`: Trains and evaluates the XGBoost regression model, prints the training and testing performance metrics and gain-based feature importance values, and generates the feature importance and SHAP summary plots. The SHAP summary plot is presented in Fig. S2 of the Supplementary Information.
- `cost_prediction_inputs.csv`: Contains the input dataset used in this work, comprising 64,440 geographic locations.
- `xgboost_predictions.csv`: Contains the feature values, actual system costs, predicted system costs, and absolute prediction errors for the held-out test dataset.

## Data Preparation

All input grids use correctly indexed longitude values. The system cost grid was corrected using the longitude-shift procedure described in Folders 2 and 5 before generating the XGBoost input CSV. The capacity factor and drought-day grids were generated using correctly indexed capacity factor data and therefore did not require an additional longitude shift.

The North and South Poles (90°N and 90°S) are explicitly excluded from the regression dataset because resource-variability metrics at the geographic poles are difficult to interpret, particularly when the mean wind capacity factor is zero. The remaining dataset contains all 64,440 nonpolar locations on the global 1° grid.

## Running the Analysis

1. Update the file paths in both Python scripts to match the locations of the input and output files on your computer.
2. Run `Create XGBoost input file.py` to generate `cost_prediction_inputs.csv`.
3. Run `run_XGBoost.py` to train the model, evaluate its performance, and generate the prediction CSV and plots.

The model uses six input features: absolute latitude, longitude, average wind capacity factor, average solar capacity factor, number of wind drought days, and number of solar drought days. The dataset is randomly split into 80% training and 20% testing subsets using a fixed random seed of 42. The model uses 500 trees, a maximum tree depth of 4, and a learning rate of 0.03. SHAP values are calculated for the test dataset.