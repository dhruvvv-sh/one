# NREL pressure-response study: initial exploratory analysis

**Scope update:** The active project is data-driven forecasting. The physical-model work suggested below is no longer planned. The initial steady-pressure proxy is historical only. See [DATA_DRIVEN_REPORT.md](DATA_DRIVEN_REPORT.md) for the current analysis.

Source: user-supplied `649.zip`, original [Marine Energy Data Repository submission 649](https://mhkdr.openei.org/submissions/649), and Sitterley et al., *Membranes* 2025, [doi:10.3390/membranes15080243](https://doi.org/10.3390/membranes15080243). Archive SHA-256 and scikit-learn version are in `audit.json`. The authors already investigate whether steady-state membrane-transport parameters predict ramped performance; a novelty claim requires a more detailed comparison with that work.

## Initial experiment

This is exploratory. The split was defined in the script before the first analysis but the 300 and 400 psi outcomes have now been examined; neither is an untouched final test. Different ramps share the same experimental apparatus and may share experimental history. The sinusoidal and wave-profile data were not opened by this script, but were previously inventoried; they are not guaranteed independent experiments.

The task predicts recorded permeate flow 10 seconds ahead using only measurements at the origin. Training uses the 100 and 200 psi ramp-amplitude files, with equal total weight per file; the 300 psi file is designated validation and 400 psi test. Each file includes all seven ramp durations and overlapping cycles. Origin samples are spaced every 20 records, approximately 5 s. Each target is the first measurement 10–10.26 s later in the same continuous segment and ramp-duration setting. Gaps over 0.375 s, nonpositive times and duration changes split segments. Rows missing a predictor or target are excluded for all methods. Recorded pressure and flow at origin are inputs; future pressure and experimental phase are not. Phase at origin is used for descriptive scoring, not as an input.

Models are persistence; linear regression; random forest; and histogram gradient boosting. The additional `steady_pressure_proxy` is a straight line fitted to steady-state permeate flow versus current feed pressure, evaluated as a 10-second forecast. **It is an empirical static proxy, not a calibrated physical model or estimated membrane permeance**, and it has no future pressure input. Recorded permeate flow is compared in L/min, not the derived flux channel. Scoring uses MAE and RMSE, with origin-phase breakdowns in `metrics.csv`.

At 300 psi, persistence MAE was 0.377 L/min, versus 0.452 for linear, 0.499 for forest and 0.512 for boosting. At 400 psi, persistence MAE was 0.478, versus 0.590, 0.863 and 0.861 respectively. At 400 psi the random forest had lower MAE than persistence for origins labelled ramp-up (0.630 vs 0.796 L/min), but worse for ramp-down and low-hold; phases describe the origin, and a forecast window can cross a phase boundary. Larger changes also extend below the training pressure range, making extrapolation a possible contributor, not a proven cause. These are dependent, overlapping windows rather than independent samples. Results do not establish performance across other systems or reliably distinguish sensor delay from physical dynamics.

The audit checks missing values in candidate features, pressure ranges and file counts, not calibration, physically valid ranges, sensor delays, mass-balance closure or statistical independence. Some models achieve better RMSE despite worse MAE. These exploratory metrics are not a claim of physical-model validation or a publication-ready comparison.

Run with `/opt/miniconda3/bin/python3 research/nrel_pressure_response/experiment.py /path/to/649.zip`. Output files are overwritten; source archives remain unchanged.

## Next research steps

1. Audit sensor range, flow balance, timing, experimental chronology and pressure anomalies; define group boundaries per actual experiment and check measurement lineage.
2. Reproduce the paper's steady-state transport formulation and units; assess which parameters can be estimated before fitting. Distinguish prediction under measured future pressure from a causal forecast, and do not compare these as the same task.
3. Freeze a fresh evaluation plan, with event-level metrics and condition-level splits. Investigate whether the sinusoidal and wave-profile conditions are physically and temporally independent enough to serve as external regime checks, and preserve an untouched final cohort where feasible.
4. Compare the calibrated physics model with persistence and data-driven models on a genuinely equal-information basis. Assess whether hybrid correction is warranted without using the final cohort for tuning.
