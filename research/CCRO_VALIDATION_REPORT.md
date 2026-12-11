# CCRO validation protocol and results

11 December 2026. The protocol below was approved and executed; results and limitations are appended below. Cohort and exclusions: [preprocessing](CCRO_DATA_PREPROCESSING.md); per-file allocation: [manifest](ccro_preparation/dataset2_split_manifest.csv).

## Research estimand and partitions

Separate 30 s-ahead forecasts of permeate flow, provisional feed-pump channel and provisional recirculation-pump channel, based only on information available at forecast origin. Report exactly what historical and current measurements the forecasting model sees, especially the target history. If future pump commands are unknown, do not use them. The study is about one experimental CCRO skid and the Dataset 2 NaCl regime, not a complete desalination plant.

Use 13 earlier feed-only/recycle-only files for training, six later same-family files for validation, and 13 joint-perturbation files as the sealed family-shift stress cohort. Conditions, known controller carryover, earlier/later associations and sensor consistency must be investigated before treating files as independent; common feed and equipment make these *separated trajectories*, not proof of independent experiments. Dataset 4 is reserved as a potential later campaign-level evaluation after channel, timing and hardware equivalence are verified; it is not currently a confirmed independent test. Avoid any final fit or selection based on stress-cohort outcomes. If controller dependence across the proposed partitions is confirmed and cannot be bounded, revise groups before fitting and label the evaluation descriptive rather than independent validation.

Hyperparameter selection and preprocessing are restricted to training files using grouped forward-time folds at file or confirmed sequence level; the six held-out later files serve for protocol-level comparison and calibration of choices, never mixed at row level. Keep entire contiguous controller sequences within one fold when discovered; if there are insufficient independent sequence groups, refrain from claiming group-independent cross-validation and report this as a limitation. Fix fold assignment and any purge needed for overlapping histories/horizons before fitting. No windows cross files, gaps or boundaries.

## Metrics and uncertainty

For each target report MAE and RMSE in original units with SI conversion, and R² only when the evaluated target has sufficient nonzero variation; R² may be negative or undefined. Report pooled metrics and equal-weighted per-file distributions, all files' sample counts, target-time valve proxy and transition subgroup. Present residual-vs-time, residual-vs-prediction, observed-vs-predicted and per-file tables; do not imply residual independence. Report sensor-range flags, exclusions, nonfinite and feature-missingness counts. Estimate uncertainty via resampling genuinely independent sequence/campaign blocks only if there are enough; otherwise display per-group variation without unjustified confidence intervals.

For permeate, primary score requires target ≥0.5 L/min to remain within the documented flow-meter range; also show below-range signal-level metrics labeled as such, including discharge. This target-based restriction is a predeclared *evaluation stratum*, never a feature available at origin or a model deployment gate. Separate transition windows using target-time valve state and prior state, without allowing future mode to enter features. Compare flow and power channels separately and assess input ranges and calibration shift before interpreting external-regime results. No numerical reliability threshold has been agreed, and a high aggregate R² alone cannot establish fitness for purpose.

## Integrity controls

Retain 5 s origins, 30 s horizon and same-segment alignment from the preprocessing protocol. Verify strict as-of feature availability, correct units, no group overlap, no crossed gaps or future mode, and no preprocessing fit on held-out data. Fit each preprocessing transformation inside the relevant training fold; preserve model, data/ZIP hashes, random seeds, dependency versions and code revision. Feature importance, if computed, is predictive association: use grouped validation and correlation-aware interpretation, not causal attribution. No optimization follows automatically from forecast performance.

## 11 December 2026 — pre-training evidence and limitation

Before fitting, exact complete raw-row SHA-256 comparisons across all training/validation file pairs and whole-second recorded start/end interval checks found no matching rows and no overlapping clock intervals. See [precheck](ccro_experiment/precheck.py) and outputs. This cannot rule out controller state carryover, linked physical states, modified duplicates, clock offsets, or common water/membrane history. Validation is therefore not independent plant validation; its scores characterize held-out trajectories on the same skid. The grouped split is chronological within family, not globally prospective. The strict common eligibility and as-of rules are locked in [protocol.json](ccro_experiment/protocol.json); stress-test files remain sealed. Exact time-series construction and same-origin checks are programmatically asserted.

## Executed experiment and validation results

The precheck described above preceded fitting. On 13 source files, 3,355 candidate origins yielded 3,262 eligible training origins; on six validation files, 1,763 candidates yielded **1,721** eligible origins (42 lacked a same-segment target within 30–31 s; none failed the other common finite/valve checks). All three targets and all five methods use these same origins; the origin and target identities, per-file eligibility and horizon assertions are retained in [experiment outputs](ccro_experiment/). The flow primary row below is restricted only for **evaluation** to 1,502 outcomes ≥0.5 L/min; all other targets use all 1,721 outcomes. Training used all eligible observations, including low-flow signals, as predeclared.

| Target and scoring stratum | Model | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| Permeate, ≥0.5 L/min | Persistence | 0.1386 | 0.2979 | 0.4729 |
| | Linear | 0.1740 | 0.2175 | 0.7191 |
| | Ridge | 0.1716 | 0.2145 | 0.7267 |
| | Random forest | 0.2024 | 0.2587 | 0.6025 |
| | Gradient boosting | 0.1750 | 0.2234 | 0.7037 |
| Feed-pump channel, kW | Persistence | 0.0576 | 0.1383 | 0.5083 |
| | Linear | 0.0799 | 0.1186 | 0.6385 |
| | Ridge | 0.0798 | 0.1186 | 0.6388 |
| | Random forest | 0.0592 | 0.0881 | 0.8005 |
| | Gradient boosting | 0.0617 | 0.0915 | 0.7846 |
| Recycle-pump channel, kW | Persistence | 0.1333 | 0.2247 | 0.3568 |
| | Linear | 0.1630 | 0.2063 | 0.4580 |
| | Ridge | 0.1630 | 0.2063 | 0.4580 |
| | Random forest | 0.2466 | 0.3015 | -0.1580 |
| | Gradient boosting | 0.2090 | 0.2586 | 0.1483 |

Permeate units above are L/min, pump channels are provisionally recorded kW (not validated electrical kW). For SI, multiply L/min by 1/60,000 for m³/s and kW by 1,000 for W. R² is computed per stratum and must not be compared blindly across groups with different variances. Persistence has the lowest MAE on these reported strata, but several alternatives lower RMSE by reducing large deviations. No preagreed acceptable error threshold exists.

For the 219 **below-range flow readings**, persistence MAE/RMSE were 0.2266/0.5594 L/min; linear 0.3912/0.5559; ridge 0.3936/0.5562; random forest 0.1065/0.3226; gradient boosting 0.1546/0.3538. These are errors against an out-of-range *logged signal*, not validation against accurate low flow. R² is omitted because that target is effectively constant. On 72 records whose origin and target valve labels differ, persistence MAE was 0.5538 L/min, 0.5438 kW feed and 0.6421 kW recycle, versus 0.1498, 0.0576 and 0.1333 across all origins respectively. Endpoint comparison does not detect a switch that occurs and reverses within the horizon; valve label is a proxy rather than confirmed process phase.

Across the six files, primary-stratum per-file persistence MAE ranged 0.0739–0.2185 L/min, 0.0338–0.0850 kW feed and 0.0317–0.2687 kW recycle. [Per-file metrics](ccro_experiment/validation_per_file_primary.csv), [all phase/transition metrics](ccro_experiment/validation_metrics.csv), [predictions and residuals](ccro_experiment/validation_predictions.csv.gz), and [residual traces](ccro_experiment/persistence_residuals_by_file.png) provide detail. Points are serially correlated; no independent-run confidence interval is claimed. Validation recycle-command maximum 71.633% slightly exceeds training maximum 70.882%; range overlap alone would not establish coverage of combinations or new regimes.

The 13 joint-perturbation files remain sealed; these results cannot support claims about that regime, independent plants, or a future deployment. Results are descriptive validation on six trajectories with unresolved same-skid dependencies, unverified signal latencies and uncertain pump-power provenance. Evaluation of multiple models on this validation set also makes post-hoc selection optimistic; do not call the best result a final unbiased test.

## Horizon and regime follow-up

The initial 30 s evaluation above remains unchanged. The subsequent [horizon/regime report](FORECAST_HORIZON_OPERATING_REGIME_ANALYSIS.md) documents 10–120 s results on separately eligible cohorts and a 1,605-origin intersection, with a new lag-history feature. It checks all recorded valve labels within each forecast window, provides per-file residual and transition results, and maintains the sealed joint-pump cohort. Follow-up results must not be treated as directly identical to the original 30 s experiment because the feature set and eligibility changed. State carryover and shared plant prevent an independent-trajectory significance claim.
