# Frozen joint-pump operating-regime evaluation

11 December 2026. The [precommitted protocol](CCRO_PHYSICS_INFORMED_MODELLING.md) and SHA-256 hashes of the methodology, original 30 s configuration and all fitted model artifacts were frozen in `ccro_joint_evaluation/frozen_manifest.json` **before** opening any joint-pump CSV. On execution, all frozen hashes were verified. The previously sealed 13 Dataset 2 joint-pump files were then evaluated exactly once by the retained script; no refitting, target-driven feature selection, model modification or optimization occurred. The test has now been consumed and must not be described as a still-untouched holdout. Dataset [1] comes from the same skid, and shared feed, instrumentation, temporal/controller dependency and selection prevent describing this as independent plant validation.

## Method and counts

Use 30–31 s-ahead targets, first valid target observation in the same continuous segment, and 5 s origin bins as in the original baseline. Current target, pressure, conductivity, temperature, pump command and valve proxy at the origin are the existing model inputs. Actual sensor latency and the provisional pump-power chain remain uncertain. All candidates use the same eligible origins: 13 files, 49,276 raw rows, 2,494 candidate origins; 94 have no eligible within-segment future target, yielding **2,400** origins. Twelve runtime intervals exceeded 2 s and were segmented, not imputed. There were zero additional invalid-origin exclusions. Original three exclusions outside this group remain excluded.

Compare persistence, previously trained linear, ridge, random forest and histogram gradient boosting models, plus nonnegative projection of the existing ridge prediction for flow only. This projection is a simple physical output constraint; it is not a validated physics-based model. Metrics are computed against recorded signals with 1,999 primary flow observations ≥0.5 L/min, 401 below-range flow observations reported separately, and 2,400 observations for each power channel. Detailed [metrics](ccro_joint_evaluation/metrics.csv), [per-file eligibility](ccro_joint_evaluation/file_eligibility.csv), [source-row predictions](ccro_joint_evaluation/predictions.csv.gz), [code](ccro_joint_evaluation/evaluate_joint.py) and [metadata](ccro_joint_evaluation/metadata.json) are retained. Residual means prediction minus observed. Files are not independent replicates.

## Results

| Target (stratum) | Model | MAE | RMSE | Bias | R² |
|---|---|---:|---:|---:|---:|
| Permeate flow ≥0.5 L/min | Persistence | 0.1606 | 0.3670 | -0.0573 | -0.1111 |
| | Linear | 0.1756 | 0.2264 | 0.0849 | 0.5771 |
| | Ridge | 0.1750 | 0.2253 | 0.0830 | 0.5813 |
| | Ridge, nonnegative | 0.1750 | 0.2253 | 0.0830 | 0.5813 |
| | Random forest | 0.1632 | 0.2266 | -0.0128 | 0.5763 |
| | Gradient boosting | 0.1400 | 0.2058 | 0.0106 | 0.6507 |
| Feed-pump recorded kW | Persistence | 0.0659 | 0.1646 | -0.0131 | 0.2936 |
| | Linear | 0.0894 | 0.1359 | 0.0521 | 0.5182 |
| | Ridge | 0.0893 | 0.1358 | 0.0520 | 0.5191 |
| | Random forest | 0.0544 | 0.1047 | 0.0209 | 0.7144 |
| | Gradient boosting | 0.0546 | 0.1062 | 0.0214 | 0.7060 |
| Recycle-pump recorded kW | Persistence | 0.2325 | 0.3036 | 0.0009 | 0.1636 |
| | Linear | 0.1558 | 0.2201 | 0.0650 | 0.5605 |
| | Ridge | 0.1558 | 0.2201 | 0.0650 | 0.5606 |
| | Random forest | 0.1527 | 0.2494 | 0.0838 | 0.4358 |
| | Gradient boosting | 0.1365 | 0.2259 | 0.0597 | 0.5370 |

Flow units are L/min; provisional recorded power units are kW. Gradient boosting achieves lower aggregate MAE than persistence for each of the three logged targets on this frozen joint-pump cohort; this differs from the earlier six-file same-family validation, where persistence had lowest MAE. It also has lower MAE than persistence in 11/13 flow, 11/13 feed-power and 10/13 recycle-power files. The files remain interdependent and no confidence interval or statistical significance is claimed. Apparent transfer to this joint-perturbation regime is bounded to this dataset and setup; no reliability threshold was specified. R² is sensitive to target variation and aggregation.

Ridge generated 106 negative flow predictions among 2,400 origins; all 106 corresponded to below-range recorded flow outcomes, so its nonnegative projection changed **none** of the 1,999 primary in-range predictions and gave no primary-score benefit. For the 401 below-range readings, unconstrained versus projected ridge MAE was 0.4633 versus 0.4216 L/min, and RMSE 0.6797 versus 0.6694 L/min. This is agreement with an out-of-range logged signal, not proof of improved physical low-flow accuracy. Clipping does enforce a nonnegative predicted value, but its impact on the in-range metric is zero here and cannot support claims that physical constraints generally improve accuracy.

## Regime and remaining limitations

Logged-valve labels are proxies for filtration and drainage rather than verified physical actuator positions or complete phases. Of the 2,400 eligible power-channel origins, 2,256 have stable valve labels throughout the horizon and 144 contain a logged change. Persistence feed-channel MAE is 0.0348 kW stable versus 0.5523 kW transition; gradient boosting is 0.0438 versus 0.2242 kW. Recycle-channel persistence is 0.2019 versus 0.7112 kW; gradient boosting is 0.1151 versus 0.4713 kW. These are overlapping windows, not independent events, and part of the apparent aggregate model gain may reflect different transition behavior. Flow transition primary scoring has only 28 in-range targets. Reported pump signals are provisional and may incorporate unverified current-to-power assumptions; none is verified facility electricity consumption.

The partial mass-balance model remains a specification, not a fitted or validated physics model. New electrical metering, loop and membrane state, valve feedback and a prospective independent dataset are needed to identify a dynamic model and evaluate physics-informed forecasting rigorously. Do not tune or make further confirmatory claims using this consumed joint-pump cohort.

Reference [1]: K. Villez *et al.*, “NAWI Seedling Project: Foundational Control Methods for Water Treatment Systems—Online Actuator and Sensor Data,” ORNL, [doi:10.7481/1963162](https://doi.org/10.7481/1963162).
