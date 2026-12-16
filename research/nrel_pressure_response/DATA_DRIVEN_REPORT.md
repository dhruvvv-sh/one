# Data-driven NREL permeate-flow forecasting

## Objective and scope

Forecast recorded permeate flow at 5, 10, 30 and 60 seconds from origin-time sensor readings. This is a data-driven forecasting study, not a physical-model or pump-power study. Data are from the user-supplied NREL archive and the [associated repository](https://mhkdr.openei.org/submissions/649); source hash and configuration are in `data_driven_metadata.json`. The study uses one experimental skid and NaCl feed; it is not CCRO and does not demonstrate generalization to other plants.

## Data audit

Across four ramp and 23 sinusoid files: 197,638 observations. The six selected predictor columns had no missing values, no negative permeate flow was found, and runtime had no nonpositive steps or gaps greater than 0.375 s within files. This is a limited screen, not sensor calibration or a complete anomaly audit. Ramp segments are also split when the programmed duration changes. No actual sensor timestamps, acquisition delays, range checks, or experimental chronology were independently verified.

The recorded feed minus permeate minus reject flow has per-file medians between 0.111 and 0.539 L/min, and per-file 95th percentiles of absolute difference between 0.751 and 2.208 L/min. This is a signal-consistency diagnostic only: location, sensor uncertainty, timing, inventory and possible unmeasured boundaries have not been resolved. It does not prove a leak or sensor failure. `timing_diagnostics.csv` contains correlations between pressure increments and later flow increments, which can reflect the applied waveform, process response and filtering. They cannot isolate sensor latency. No time shift or calibration correction is applied.

## Forecast design

The script trains separately per horizon on all origins from 100 and 200 psi ramp amplitudes, giving each file equal total training weight. The previously inspected 300 and 400 psi ramp files are exploratory holdouts. All 23 sinusoidal files, inventoried before this study, are a waveform-transfer cohort; they have now been evaluated and are not untouched tests. Shared apparatus, unknown chronology and overlapping conditions preclude an independent-campaign or independent-plant claim.

Features are the current permeate flow, feed pressure, feed flow, feed conductivity, feed temperature and reject pressure. Measured pump commands, future pressure and phase are not supplied. Persistence uses the current target. Each fitted model uses the same common complete cases. Origins are every 20 records (~5 s); targets are the first record at or up to 0.26 s after the forecast horizon, in the same contiguous segment and programmed ramp duration. Ridge alpha is fixed at 10 without tuning. Linear and ridge, random forest and histogram gradient boosting are fixed exploratory baselines; training features are standardized for ridge only. The target is measured flow, not flux (which is derived from flow). Origin phase labels are used only for scoring; windows may cross phases. Each horizon has different eligible origins.

## Findings

Numbers below average file-level MAE equally, in L/min, and are not pooled-point scores. They are descriptive: ramp holdout has only two files, sinusoidal examples and forecast windows are dependent, and small files can dominate equal-file aggregates.

| Cohort | Horizon | Persistence | Linear | Ridge | Random forest | Gradient boosting |
|---|---:|---:|---:|---:|---:|---:|
| Ramp holdout | 5 s | 0.261 | 0.290 | 0.289 | 0.525 | 0.514 |
| Ramp holdout | 10 s | 0.427 | 0.520 | 0.520 | 0.694 | 0.669 |
| Ramp holdout | 30 s | 1.091 | 1.138 | 1.138 | 1.092 | 1.075 |
| Ramp holdout | 60 s | 2.106 | 1.191 | 1.191 | 1.155 | 1.107 |
| Sinusoid transfer | 5 s | 0.912 | 0.881 | 0.879 | 1.035 | 1.031 |
| Sinusoid transfer | 10 s | 1.091 | 1.012 | 1.013 | 1.146 | 1.086 |
| Sinusoid transfer | 30 s | 0.847 | 1.251 | 1.249 | 1.153 | 1.055 |
| Sinusoid transfer | 60 s | 0.758 | 2.411 | 2.409 | 1.283 | 1.256 |

At 10 s, equal-file-average ramp-origin MAE for persistence was 0.706 L/min on ramp-up and 0.677 on ramp-down; random forest was 0.552 and 0.919 respectively. At low hold persistence was 0.353 versus 0.969 for forest. This is not a causal explanation; windows can span phase changes, relative pressure range and control patterns differ, and the training set excludes lower pressure ranges in the 300 and 400 psi files. Non-monotonic horizon errors for sinusoidal data could be related to periodicity, but are not proven to be. A periodic baseline is warranted before claiming a forecasting improvement.

`forecast_metrics.csv` has per-file MAE/RMSE and phase-at-origin scores; `forecast_predictions.csv.gz` includes predictions and origin/target source row offsets (zero-based, excluding CSV header). `data_audit.csv` contains per-file screening and `timing_diagnostics.csv` descriptive correlations. No false precision or confidence interval is implied.

## Next steps

Investigate phase transitions at event level and time-ordered residuals; examine per-file and pressure-range performance and periodicity; check the ability to forecast when future control changes are unknown; request documented sensor ranges, timestamps, test chronology and an independent campaign. Define a precommitted fresh evaluation set before selecting a best model. The 300/400 ramp and 23 sine files have been used in exploratory analysis and must not be presented as a fresh untouched test. WEC waveform experiments were not read in this analysis; whether they are independent enough for future evaluation remains unresolved.

Run `/opt/miniconda3/bin/python3 research/nrel_pressure_response/data_driven.py /path/to/649.zip`; outputs overwrite existing generated files and raw input is unchanged.
