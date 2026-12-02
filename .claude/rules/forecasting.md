---
paths:
  - "src/forecasting/**"
  - "tests/test_forecasting*"
---
# Forecasting rules
- Split by time (train < validation < test). Never `train_test_split` with shuffle.
- Every model is reported against a seasonal-naive baseline (same hour, previous week) with MAE and RMSE.
- Build features using only data available at prediction time (lags >= horizon, forecast weather only if it would exist at that time). Add a test that fails if a feature uses future rows.
- Log params, metrics and the data window to MLflow for every run.
- Never tune on the test split.
