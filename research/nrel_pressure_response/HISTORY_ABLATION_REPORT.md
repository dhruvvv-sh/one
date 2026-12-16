# Recent-history forecasting comparison

## Question and design

Does adding the measured permeate flow and feed pressure from approximately five seconds before forecast origin improve predictions? Each model sees current flow, pressure, feed flow, conductivity, temperature and reject pressure; the history version adds the two five-second-old values. These are raw lagged readings, not separately calculated rates. No future inputs or phase labels are supplied. A five-second-old observation is matched within 0.26 seconds, inside the same contiguous segment. All models and persistence are evaluated on identical origins with valid history and target for each horizon. Training uses the same two ramp-amplitude files and equal file weights as the prior study. Ridge (alpha 10), random forest (100 trees, min leaf 5) and histogram gradient boosting are each fitted with and without history using the same settings. No hyperparameter tuning was performed for either version.

The 300/400 psi ramps and all 23 sinusoid files have been inspected repeatedly. This is a paired exploratory ablation, not a fresh confirmatory test, independent campaign, or independent plant. Forecasts and cycles overlap. Model settings differ from the first study's forest bootstrap setting, and the added history condition changes the eligibility cohort; do not directly compare its scores with earlier tables. Each horizon has its own cohort. Time alignment, dynamic sensor latency, measurement accuracy and signal lineage remain unverified.

## Results

Equal-weight mean of per-file MAE in L/min, not pooled-point MAE. Ramp cohort has two files, sine cohort has 23. MAE was computed on equal origins within each horizon and file.

| Cohort | Horizon | Persistence | Ridge current → history | Forest current → history | Boosting current → history |
|---|---:|---:|---:|---:|---:|
| Ramp | 5 s | 0.261 | 0.290 → 0.284 | 0.510 → 0.502 | 0.513 → 0.496 |
| Ramp | 10 s | 0.428 | 0.520 → 0.507 | 0.681 → 0.653 | 0.676 → 0.633 |
| Ramp | 30 s | 1.094 | 1.137 → 1.077 | 1.088 → 1.025 | 1.070 → 1.016 |
| Ramp | 60 s | 2.110 | 1.192 → 1.210 | 1.150 → 1.011 | 1.125 → 0.857 |
| Sinusoid | 5 s | 0.940 | 0.906 → 0.998 | 1.039 → 1.036 | 1.050 → 1.040 |
| Sinusoid | 10 s | 1.108 | 1.028 → 1.269 | 1.144 → 1.162 | 1.099 → 1.112 |
| Sinusoid | 30 s | 0.840 | 1.244 → 1.353 | 1.152 → 1.147 | 1.017 → 1.006 |
| Sinusoid | 60 s | 0.795 | 2.423 → 2.567 | 1.283 → 1.535 | 1.241 → 1.834 |

History reduced forest and boosting errors on average across these two ramp files at every tested horizon, but did not consistently improve sinusoidal transfer. On 10 s ramp-origin scores, forest MAE averaged 0.559 → 0.465 for ramp-up and 0.901 → 0.768 for ramp-down, while low-hold changed 0.937 → 0.935. Phase is at origin and the target window can cross multiple phases. The two added measurements are tested jointly, so their individual contribution is unknown. This does not establish a causal effect or a reliable improvement on a new plant. Reused validation and exploratory comparisons bias winner selection. The previous periodic baseline used a stricter common-origin cohort; it has not been recomputed against these predictions and its previous results should not be directly ranked against this table.

Per-file and origin-phase outputs are in `history_ablation_metrics.csv`; paired predictions and row indices are in `history_ablation_predictions.csv.gz`. Reproduce with `/opt/miniconda3/bin/python3 research/nrel_pressure_response/history_ablation.py /path/to/649.zip`. Input is read without mutation; outputs are overwritten. Next, examine paired event-level errors and whether pressure history and flow history separately help, then use an independent campaign or a carefully preserved, genuinely unexamined evaluation cohort to confirm a prespecified result.
