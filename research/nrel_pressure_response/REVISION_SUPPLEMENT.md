# Revision supplement: robustness, provenance and model comparison

## Model comparison and selection

The wave protocol pre-specified persistence and histogram gradient boosting only; it was frozen before wave scoring. Ridge and random forest were added **after the wave outcomes were known**, using the same forecast origins, training data, features and fixed hyperparameters. The supplement does not retroactively make those comparisons prespecified or independent. Ridge uses standardized predictors and alpha=10; random forest uses 100 trees, min_samples_leaf=5 and random_state=42. Histogram gradient boosting uses 150 iterations, 15 maximum leaves, min_samples_leaf=20 and random_state=42. Parameters were fixed for exploratory baselines, not selected by an exhaustive tuning procedure. Train on two ramp-amplitude files with equal total weight. Neither wave data nor these post-hoc scores were used for parameter tuning. Complete per-file MAE and RMSE are in `wave_metrics.csv` and `wave_supplementary_metrics.csv`; current and lag ablations are reported separately.

| Wave | Horizon | Persistence | Ridge current | Forest current | Boosting current |
|---|---:|---:|---:|---:|---:|
| SS6 | 10 s | 0.403 | 0.363 | 0.386 | 0.386 |
| SS4 | 10 s | 0.413 | 0.421 | 0.498 | 0.416 |
| SS6 | 60 s | 0.491 | 0.644 | 0.615 | 0.574 |
| SS4 | 60 s | 0.647 | 1.633 | 0.986 | 0.978 |

All values are MAE in L/min, on identical eligible origins per file/horizon. Small score differences do not establish statistical superiority. Any model ranking using these post-hoc results is exploratory.

## Error distributions and conditional uncertainty

`error_distributions_per_file.csv` reports count, signed bias, MAE, RMSE, median and 90th/95th/99th percentiles of absolute error for every saved exploratory and frozen-wave model/file/horizon. The distributions describe overlapping forecast windows, not independent samples. The file also contains the post-hoc Ridge and Random Forest wave distributions, separately labeled.

`wave_conditional_block_bootstrap.csv` evaluates the paired difference in absolute error (pressure-history boosting minus current-only boosting) with 2,000 moving-block resamples of the **fixed predictions** within each file. Nominal block lengths are 60 s and 120 s (12 and 24 origin samples at the nominal 5 s grid); no blocks cross gaps, seed 42. These choices are sensitivity checks, not established correlation lengths. The intervals condition on the fitted models, observed file and stationarity-like resampling assumptions, and ignore parameter/training uncertainty, model selection, long-term dependence, sensor errors and between-experiment variability. They are not confidence intervals for performance at a new plant or prospective prediction intervals. There are only two wave records and unknown independence, so a population-level cross-experiment interval is not defensible.

At 60 s, paired MAE differences were +0.426 L/min in SS4 and +0.160 in SS6. Conditional 60 s-block percentile intervals were [0.389, 0.469] and [0.125, 0.192], respectively; 120 s-block intervals were [0.375, 0.475] and [0.119, 0.195]. These quantify sensitivity to resampled windows within each observed file, not evidence of generality.

## Experimental provenance

The [source paper](https://doi.org/10.3390/membranes15080243) and [repository metadata](https://mhkdr.openei.org/submissions/649) describe a single SW30-4040 element, a recirculating saltwater tank, nominal 4 Hz acquisition, pressure sensors calibrated against an in-line analog gauge and conductivity probes calibrated with standards. These are reported calibration procedures, not calibration certificates, error bounds, acquisition latencies, or proof every file used the same calibration.

The repository says startup, shutdown and inter-experiment data were clipped. Its publication/submission date is not an experimental timestamp. The available sources inspected do not establish actual run order, dates, reset/cleaning events, membrane age/condition by run, or whether runs share state. Source file names or archive order cannot answer those questions. Individual sensor clock alignment, flow meter calibration and dynamic response also remain unresolved. We have not contacted the authors. Independent measurements or author-supplied logs are required; do not imply these gaps have been resolved.

## Closest related work and novelty

[Li, 2026, *Desalination*, journal pre-proof](https://doi.org/10.1016/j.desal.2026.120873) uses the same NREL experimental dataset and explicitly reports whole-experiment cross-validation and transfer across sinusoidal, ramp and WEC conditions using a physics-guided learned memory closure. It uses sensor-conditioned flux prediction with contemporaneous measurements; those results are not directly comparable to our 10/60-second forward forecasts. This is a substantial overlap in dataset, history, and cross-waveform transfer; claims that these elements are novel would be incorrect. A potential narrower contribution is a transparent comparison of origin-only forward forecasting, history ablations and persistence/known-period baselines across those conditions, conditional on further literature review and independent evaluation.

The [original dataset paper](https://doi.org/10.3390/membranes15080243) compares membrane-transport formulations against ramps; [Es Sellami et al., 2026](https://doi.org/10.3390/membranes16100328) study temporal generalization in another plant, with a [published correction](https://www.mdpi.com/2077-0375/16/11/383). [Pham et al., 2024](https://doi.org/10.36001/phmconf.2024.v16i1.4144) forecast RO pressure, rather than the present target. Literature search is targeted, not systematic or exhaustive. Publication novelty remains uncertain.

## Data citation and files

Sitterley K, Jenne S, Binger Z. *Experimental Wave Desalination Data with Variable Feed and Pressure Input* [dataset]. National Renewable Energy Laboratory, Marine and Hydrokinetic Data Repository, 29 July 2025. https://mhkdr.openei.org/submissions/649. The repository displays Creative Commons access; determine the exact applicable license and distribution conditions before publication. No DOI was displayed in the repository citation examined; do not invent one.

Reproduce existing saved wave scores with `wave_evaluation.py /path/to/649.zip`, post-hoc scores with `wave_supplementary_models.py /path/to/649.zip`, and distributions and block sensitivity with `robustness_analysis.py` after the prior analysis outputs exist. All source files remain unchanged. The frozen protocol hash remains fixed; supplementary models do not replace the original evaluation.
