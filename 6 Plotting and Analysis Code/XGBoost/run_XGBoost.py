import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from xgboost import XGBRegressor
import shap

# =========================================================
# USER INPUTS
# =========================================================

input_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\XGBoost\cost_prediction_inputs.csv"
output_predictions_csv = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\XGBoost\xgboost_predictions.csv"
output_feature_importance_png = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\XGBoost\xgboost_feature_importance.png"
output_shap_summary_png = r"C:\Users\covel\OneDrive\Desktop\Dominic Diesel Dac\HPC Files\XGBoost\xgboost_shap_summary.png"

target_column = "system_cost"
use_log_target = False

random_seed = 42
test_fraction = 0.2

# =========================================================
# LOAD DATA
# =========================================================

df = pd.read_csv(input_csv)

# Optional engineered features
if "latitude" in df.columns:
    df["abs_latitude"] = df["latitude"].abs()
    
# =========================================================
# FEATURE LIST
# =========================================================

feature_columns = [
    "abs_latitude",
    "longitude",
    "avg_wind_cf",
    "avg_solar_cf",
    "wind_droughts",
    "solar_droughts",
]

# Keep only columns that actually exist
feature_columns = [c for c in feature_columns if c in df.columns]

if target_column not in df.columns:
    raise ValueError(f"Target column '{target_column}' not found in CSV.")

if len(feature_columns) == 0:
    raise ValueError("No feature columns found. Check your column names.")

# Drop rows with missing values in features or target
model_df = df[feature_columns + [target_column]].copy()
model_df = model_df.replace([np.inf, -np.inf], np.nan).dropna()

X = model_df[feature_columns].copy()
y = model_df[target_column].copy()

# Optional log transform
if use_log_target:
    if (y <= 0).any():
        raise ValueError("Target contains non-positive values, cannot use log transform.")
    y_model = np.log10(y)
else:
    y_model = y.copy()

# =========================================================
# TRAIN / TEST SPLIT
# =========================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y_model,
    test_size=test_fraction,
    random_state=random_seed
)

# =========================================================
# MODEL
# =========================================================

model = XGBRegressor(
    n_estimators=500,
    max_depth=4,
    learning_rate=0.03,
    subsample=0.85,
    colsample_bytree=0.85,
    reg_alpha=0.0,
    reg_lambda=1.0,
    objective="reg:squarederror",
    random_state=random_seed,
    booster="gbtree",
    importance_type="gain",
)

model.fit(X_train, y_train)

# =========================================================
# PREDICTIONS
# =========================================================

y_pred_train = model.predict(X_train)
y_pred_test = model.predict(X_test)

if use_log_target:
    y_train_true = 10 ** y_train
    y_test_true = 10 ** y_test
    y_pred_train_true = 10 ** y_pred_train
    y_pred_test_true = 10 ** y_pred_test
else:
    y_train_true = y_train
    y_test_true = y_test
    y_pred_train_true = y_pred_train
    y_pred_test_true = y_pred_test

# =========================================================
# METRICS
# =========================================================

def print_metrics(name, y_true, y_pred):
    r2 = r2_score(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    print(f"{name} R^2   = {r2:.4f}")
    print(f"{name} MAE   = {mae:.4f}")
    print(f"{name} RMSE  = {rmse:.4f}")
    print()

print("===== MODEL PERFORMANCE =====")
print_metrics("Train", y_train_true, y_pred_train_true)
print_metrics("Test", y_test_true, y_pred_test_true)

# =========================================================
# ORDER FOR PLOTS
# top -> bottom in SHAP summary plot
# =========================================================

desired_order = [
    "wind_droughts",
    "solar_droughts",
    "avg_wind_cf",
    "avg_solar_cf",
    "abs_latitude",
    "longitude"
]

desired_order = [f for f in desired_order if f in feature_columns]

pretty_names = {
    "wind_droughts": "Wind droughts",
    "solar_droughts": "Solar droughts",
    "avg_wind_cf": "Average wind CF",
    "abs_latitude": "Latitude (absolute value)",
    "avg_solar_cf": "Average solar CF",
    "longitude": "Longitude"
}

# =========================================================
# FEATURE IMPORTANCE PLOT
# =========================================================

importance_series = pd.Series(model.feature_importances_, index=feature_columns)

# Reorder to desired order for display consistency

importance_ordered = importance_series.reindex(desired_order)[::-1]

plt.figure(figsize=(10, 7))
plt.barh(
    [pretty_names.get(f, f) for f in importance_ordered.index],
    importance_ordered.values
)
plt.xlabel("XGBoost Feature Importance")
plt.ylabel("Feature")
plt.title("Feature Importance for System Cost Prediction")
plt.tight_layout()
plt.savefig(output_feature_importance_png, dpi=600, bbox_inches="tight")
plt.show()

importance_sorted = importance_series.sort_values(ascending=False)
print("\n=== Feature Importance (XGBoost) ===\n")
print(importance_sorted.to_string(float_format="%.4f"))

# =========================================================
# SHAP ANALYSIS
# =========================================================

explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)

# Reorder columns and SHAP values to desired order
X_test_ordered = X_test[desired_order].copy()
ordered_indices = [feature_columns.index(f) for f in desired_order]
shap_values_ordered = shap_values[:, ordered_indices]

# Rename columns for prettier display
X_test_ordered = X_test_ordered.rename(columns=pretty_names)

plt.figure(figsize=(10, 7))
shap.summary_plot(
    shap_values_ordered,
    X_test_ordered,
    sort=False,
    show=False
)
plt.tight_layout()
plt.savefig(output_shap_summary_png, dpi=600, bbox_inches="tight")
plt.show()

# =========================================================
# SAVE TEST PREDICTIONS
# =========================================================

pred_out = X_test.copy()
pred_out["actual_cost"] = y_test_true
pred_out["predicted_cost"] = y_pred_test_true
pred_out["abs_error"] = np.abs(pred_out["actual_cost"] - pred_out["predicted_cost"])
pred_out.to_csv(output_predictions_csv, index=False)

print(f"Saved predictions to: {output_predictions_csv}")
print(f"Saved feature importance plot to: {output_feature_importance_png}")
print(f"Saved SHAP summary plot to: {output_shap_summary_png}")