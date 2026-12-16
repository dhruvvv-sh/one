# Transition errors and periodic baseline

This is an exploratory follow-up using the already-consumed ramp and sinusoidal cohorts described in [DATA_DRIVEN_REPORT.md](DATA_DRIVEN_REPORT.md). No new model is trained. Neither cohort is an untouched test; both come from the same apparatus with unknown shared history.

## Periodic baseline

For each sinusoidal experiment, the baseline predicts flow at target time t+h using the last recorded flow at or before t+h−T, where T is the recorded experiment period. It requires T to be known at forecast origin, h ≤ T and a valid earlier observation no later than the origin; no later target measurement is used. In actual deployment a known period may not exist. Periods come from the experiment metadata, not estimated online. Compare models on exactly those same eligible origins. First-cycle origins are excluded, and model values in this table are not directly comparable to the previous report's larger cohort. Data are not smoothed.

| Horizon | Files | Origins | Persistence | Periodic | Linear | Random forest | Gradient boosting |
|---:|---:|---:|---:|---:|---:|---:|
| 5 s | 23 | 1,255 | 0.948 | 0.738 | 0.916 | 1.064 | 1.058 |
| 10 s | 23 | 1,255 | 1.111 | 0.738 | 1.030 | 1.163 | 1.101 |
| 30 s | 12 | 1,007 | 0.870 | 0.320 | 1.329 | 1.232 | 1.119 |
| 60 s | 6 | 678 | 0.305 | 0.305 | 2.688 | 1.292 | 1.266 |

Entries are equally weighted mean of per-file MAE, L/min. At 60 s the eligible files have period 60 s, so periodic and persistence reference the same origin observation; the tie is structural, not two independent findings. Eligibility differs by horizon and excludes horizons longer than the waveform period, so rows cannot be used as an all-file horizon comparison. Repeated cycles and files are dependent. Results indicate that simple known-period forecasts deserve inclusion; they do not imply real seawater or plant conditions are periodic or that the period is known in advance.

## Recorded ramp phase transitions

An event is a recorded phase-label change within the same programmed ramp-duration segment. A forecast is attributed to an event if its origin precedes it and its target is at or after it; all 5-second-spaced origins crossing an event are averaged to obtain event MAE, then events are averaged equally. One window may cross multiple events. These are repeated programmed cycles, not independent experiments or confirmed physical state changes.

For 10-second windows over the two held-out ramp files, 545 events had eligible predictions per model. Mean event MAE: persistence 1.555, linear 1.446, ridge 1.445, random forest 1.316 and gradient boosting 1.356 L/min. On 140 low-hold to ramp-up events, forest MAE was 1.089 versus persistence 1.646; on 126 ramp-down to low-hold events, forest was 1.599 versus persistence 1.383. Event counts are not statistical replication. This suggests performance varies with transition type, but changing pressure ranges, rate and target-time phase are confounded. Further analysis should compare by file, duration and pressure range and inspect individual traces.

`periodic_common_origin_metrics.csv` and `periodic_predictions.csv.gz` contain per-file results and predictions; `transition_event_metrics.csv` records event row offsets and results. Reproduce by running `data_driven.py` first, then `events_periodic.py` with the same archive path. The wave-profile data remain unevaluated in these scripts, but independence and final-test suitability are not established. Neither a best-model selection nor independent validation is justified from these exploratory comparisons.
