# Short-term permeate-flow forecasting across changing pressure patterns in an experimental reverse-osmosis system

**Working research draft — 17 December 2026**  
**Authors:** [To be completed]  
**Status:** Exploratory single-apparatus study. Results, literature coverage, author contributions and publication suitability require review. This draft does not claim a validated digital twin or independent plant validation.

## Abstract

Reverse-osmosis (RO) systems exposed to changing pressure require forecasts that remain useful when operating patterns differ from the conditions used to train a model. This exploratory study examines short-term forecasts of recorded permeate flow using data from an experimental RO system operated under controlled pressure ramps, sinusoidal profiles and wave-derived profiles. Forecasts were trained on two ramp-amplitude conditions and compared with persistence and, for sinusoidal tests with a known period, a periodic baseline. We assessed whether adding pressure or permeate-flow readings from approximately five seconds earlier improved predictions. On two held-out ramp-amplitude files, adding pressure history reduced 60-second gradient-boosting mean absolute error (MAE), averaged equally across files, from 1.125 to 0.830 L/min. On the two wave-profile files, the same feature increased MAE relative to current-only gradient boosting at both tested horizons; persistence achieved 60-second MAEs of 0.647 and 0.491 L/min. A known-period baseline also performed strongly on a matched subset of sinusoidal forecasts. These results suggest that the value of recent history varies with pressure pattern. The observations come from one apparatus, with uncertain experiment chronology and dependent forecast windows, and do not establish performance at an independent plant.

**Keywords:** reverse osmosis; permeate-flow forecasting; pressure variation; time series; operating-pattern transfer; persistence baseline

## 1. Introduction

Reverse osmosis is commonly operated under controlled conditions, but integration with variable energy sources can introduce changes in feed pressure and flow. Forecasts of permeate production may be useful when assessing how such systems respond. However, a model that performs well under one operating pattern may be less reliable when the pressure pattern changes.

Sitterley, Binger and Jenne used this experimental source to compare constant and pressure-dependent membrane-transport parameters under steady and ramped operation [1]. The present draft studies a different but related question: whether short-horizon statistical forecasts trained on pressure ramps retain accuracy under other pressure profiles. Prior RO work has also considered time-series prediction of differential pressure [2] and time-aware forecasting and operating-regime validation [3]. Li [5] used the same NREL dataset to study a physics-guided memory model across sinusoidal, ramp and wave-profile conditions, using contemporaneous sensor-conditioned flux prediction rather than the origin-only forward forecast considered here. This substantial overlap limits any novelty claim. Therefore, neither RO forecasting nor evaluation under changing conditions should be presented as novel by itself.

The research question is: **How do data-driven permeate-flow forecasts and the value of recent sensor history change when forecasts trained on pressure ramps are evaluated across different pressure patterns?** We examine persistence, linear and tree-based models, and a known-period baseline where applicable. The results are intended to identify patterns for further validation, not to establish causal relationships.

## 2. Data and experimental system

The analysis uses experimental data from Marine and Hydrokinetic Data Repository submission 649 [4] and the associated publication [1]. The apparatus includes an RO membrane supplied with synthetic NaCl feed. Feed, permeate and reject streams are measured; both permeate and reject return to the feed tank. The source documentation reports a nominal 0.25-second measurement interval. This arrangement is **not the closed-circuit RO pilot** used in the separate NAWI analyses.

The archive provides steady-state, ramp, sinusoidal and wave-derived pressure experiments. The present forecasting work uses four ramp files, 23 sinusoidal files and two wave-profile files. The initial audit counted 197,638 rows across the ramp and sinusoidal files. It found no missing values in the six selected forecasting inputs, no negative permeate-flow readings, and no nonpositive runtime steps or within-file gaps above 0.375 seconds. These checks do not establish sensor calibration, measurement accuracy, acquisition latency or independence of experiments.

The wave profiles were generated using wave-energy simulation outputs and applied to the experimental apparatus. Before forecast scoring, the files were inventoried and underwent a basic quality screen. The chronological relationship between the wave, ramp and sinusoidal experiments has not been confirmed.

![Schematic of the forecasting study](paper_figures/study_design.png)

**Figure 1.** Study design. Forecast models were trained on the 100- and 200-psi ramp-amplitude files. The 300- and 400-psi ramp files were examined exploratorily; sinusoidal files were used for a separate exploratory transfer comparison; and the two wave-profile files were assessed using a protocol frozen before their model forecasts were scored. All groups came from the same apparatus.

## 3. Methods

### 3.1 Forecasting task and inputs

The target was the recorded permeate flow, in L/min, at a future time horizon. Ramp and sinusoidal analyses considered 5-, 10-, 30- and 60-second horizons; the frozen wave evaluation considered 10 and 60 seconds. For each eligible origin, fitted models used the current permeate flow, feed pressure, feed flow, feed conductivity, feed temperature and reject pressure. Depending on the experiment, a model also received the permeate-flow reading, feed-pressure reading, or both from approximately five seconds earlier. Future sensor readings and future phase labels were not used as inputs.

The first suitable target measurement within 0.26 seconds after the requested horizon was selected within the same continuous segment. Origins were sampled approximately five seconds apart. For the paired history comparisons, all models—including persistence—were evaluated on the same eligible origins with valid history and target measurements. Forecast windows overlap, and the number of eligible points can differ between horizons.

### 3.2 Models and baselines

Persistence predicts that the current permeate flow remains unchanged. Ridge regression, random forest and histogram gradient boosting were trained for each forecast horizon. Training used the 100- and 200-psi ramp-amplitude files with equal total weight per file. Ridge uses alpha 10 with training-fitted standardization; random forest uses 100 trees with minimum leaf size 5; histogram gradient boosting uses 150 iterations, 15 maximum leaves and minimum leaf size 20. Tree random seeds are 42. These were fixed exploratory baseline settings, not exhaustively tuned. Ridge and random forest wave results were added after wave scoring and are post-hoc; only persistence and boosting were included in the frozen wave protocol. Model configurations and software details are recorded with the analysis scripts.

For the sinusoidal experiments, a periodic baseline used the flow recorded approximately one known cycle before the target time, provided that observation was available at the forecast origin. This baseline uses the programmed experiment period, which may not be known for a real plant. Its comparisons were restricted to the same origins as the competing forecasts.

### 3.3 Evaluation and limitations of the split

Errors were evaluated using MAE and root mean squared error (RMSE). Results for the ramp and sinusoidal cohorts are presented as equally weighted averages of per-file MAE where specified; wave results are shown for each file separately. The 300- and 400-psi ramp files and the sinusoidal files had been inspected repeatedly during exploratory analysis. The wave forecasting protocol was fixed and hashed before wave outcomes were scored, although the files had already been inventoried and screened.

Because all experiments used one apparatus and their chronology is uncertain, none of these comparisons establishes independent plant-level generalization. Individual forecast windows and repeated programmed cycles are dependent. All reported findings should be interpreted in that context.

## 4. Results

### 4.1 Recent history on held-out pressure ramps

Table 1 summarizes the paired feature-history comparison on the two exploratory held-out ramp files. Adding recent pressure reduced gradient-boosting MAE at both 10 and 60 seconds, but persistence remained strongest at 10 seconds. At 60 seconds, adding pressure history reduced the mean per-file MAE from 1.125 to 0.830 L/min. These averages describe two files, not two independent plant experiments.

**Table 1.** Mean per-file MAE (L/min) on 300- and 400-psi ramp-amplitude files; same eligible origins within each horizon.

| Forecast horizon | Persistence | Boosting: current | Boosting: + pressure history | Boosting: + flow history |
|---:|---:|---:|---:|---:|
| 10 s | 0.428 | 0.676 | 0.626 | 0.680 |
| 60 s | 2.110 | 1.125 | 0.830 | 0.917 |

![Ramp forecast comparison](paper_figures/ramp_comparison.png)

**Figure 2.** Forecast error on the two held-out ramp files. Bars for the three fitted methods represent gradient boosting with the indicated inputs; the first bar is persistence. Values are mean per-file MAE. The two horizon cohorts are not identical.

### 4.2 Forecast errors near transitions

A descriptive event analysis grouped forecasts whose windows crossed a recorded pressure-phase transition. At a 10-second horizon, random forest had lower average error than persistence during low-hold-to-ramp-up transitions in 13 of 14 file-by-ramp-duration combinations. The advantage was not universal: for the slowest 60-second ramp duration, persistence had a lower average error for that transition type. These are repeated programmed events and overlapping windows rather than independent trials.

![Example pressure increase and forecast points](event_ramp_up.png)

**Figure 3.** Example of one recorded low-hold-to-ramp-up transition in the 400-psi ramp file. Points show 10-second forecasts plotted at their target time; predictions were made using readings available 10 seconds earlier. The dashed line indicates the recorded phase change. This example illustrates model behavior and is not a representative effect estimate.

### 4.3 Sinusoidal-pressure comparison

On the sinusoidal subset where an earlier cycle was available and the experiment period was known, a periodic baseline achieved a mean per-file MAE of 0.745 L/min at 10 seconds, compared with 1.119 L/min for persistence and 1.107 L/min for current-only gradient boosting. This comparison used 1,249 common origins across 23 files. At 30 seconds, the corresponding periodic MAE was 0.317 L/min on 1,001 origins across 12 files. The cohorts differ by horizon and the known-period baseline receives information that may not be available in an uncontrolled operating environment.

![Matched sinusoidal forecast comparison](paper_figures/sinusoid_periodic.png)

**Figure 4.** Known-period, persistence and current-input boosting forecasts on matched sinusoidal origins. Values are equally weighted mean per-file MAE. Eligibility and file counts differ across horizons; the known-period method requires the experiment period at forecast time.

### 4.4 Wave-profile evaluation

In the two wave-profile files, adding pressure history increased gradient-boosting MAE relative to current-only boosting at both horizons. Persistence had the lowest MAE among the evaluated methods for both 60-second wave forecasts. At 10 seconds, differences were smaller and the lowest-error method differed between files.

**Table 2.** Wave-profile MAE (L/min) on identical eligible origins within each file and horizon. The wave protocol was recorded before scoring; the same-apparatus evaluation has now been consumed.

| Profile | Horizon | Origins | Persistence | Boosting: current | + pressure history | + flow history |
|---|---:|---:|---:|---:|---:|---:|
| Sea state 6 | 10 s | 867 | 0.403 | 0.386 | 0.502 | 0.402 |
| Sea state 4 | 10 s | 947 | 0.413 | 0.416 | 0.440 | 0.410 |
| Sea state 6 | 60 s | 857 | 0.491 | 0.574 | 0.734 | 0.581 |
| Sea state 4 | 60 s | 937 | 0.647 | 0.978 | 1.404 | 1.135 |

**Supplementary model comparison.** Ridge and random forest were evaluated on the same wave points after the frozen wave results were known. For current-only inputs at 60 seconds, Ridge and forest MAEs were 0.644 and 0.615 L/min for sea state 6, and 1.633 and 0.986 L/min for sea state 4; persistence was lower in both files. These results are post-hoc and do not revise the frozen protocol. Complete per-file model scores and error distributions are in the revision supplement.

![Wave forecast comparison](paper_figures/wave_comparison.png)

**Figure 5.** MAE for each wave-profile file. Gradient-boosting variants were trained on the same ramp-amplitude files; persistence carries the current permeate reading forward. Bars do not show uncertainty and the profiles are not independent plants.

## 5. Discussion

The usefulness of recent history depended on the evaluation conditions. On the two ramp holdouts, pressure history improved the 60-second gradient-boosting score. The same feature increased errors in the wave-profile evaluation. This outcome cautions against assuming that a feature improvement observed under one programmed operating pattern transfers to a different pattern.

A post-hoc screen considered pressure outside the observed training range and recent pressure-change magnitude. Some wave origins were below the minimum training pressure, but lower-than-training pressure did not consistently correspond to larger errors for every model and profile. Pressure, waveform, time, sensor behavior and other variables remain confounded. The analysis therefore does not establish why history transfer failed.

The sinusoidal result highlights the importance of simple baselines. When the period was supplied, the periodic forecast was difficult to beat on the matched subset. This is a useful benchmark for controlled experiments, but assumes prior knowledge of periodicity and should not be presented as a universally available plant forecast.

![Wave forecast errors by origin pressure](paper_figures/wave_pressure_strata.png)

**Figure 6.** Exploratory 60-second wave-forecast MAE grouped by whether feed pressure at the origin was below the observed minimum in the training ramp files (688.006 psi) or within their observed range. Bins are post hoc, observations overlap, and pressure range is confounded with operating conditions. The figure does not establish why errors occurred.

### Limitations

This is a single-apparatus analysis with synthetic feed and unknown chronology between experiment groups. The wave and ramp profiles may share experimental history. Forecast windows overlap; large observation counts do not imply an equivalent number of independent experiments. Measurement timing, sensor accuracy and data lineage require further verification. The training ramp pressures do not cover every pressure observed in the held-out profiles. Results for the ramp and sinusoidal files were examined repeatedly, and post-hoc analyses are not confirmatory. The wave evaluation was pre-specified but contains only two same-apparatus profiles. Conditional within-file moving-block sensitivity intervals for the paired boosting MAE difference are supplied in the revision supplement. They hold trained models fixed and do not measure training, between-experiment or plant-to-plant uncertainty; they are not prospective prediction intervals. No population-level confidence interval or independent plant validation is claimed.

## 6. Conclusions and future work

In this exploratory study, simple baselines were competitive for short-term permeate-flow forecasts. Adding recent pressure improved some gradient-boosting forecasts under held-out ramps but did not improve the corresponding wave-profile forecasts. A known-period baseline also performed strongly under controlled sinusoidal operation. These findings motivate evaluating forecasting methods across operating patterns rather than selecting a model from a single condition.

Future work should obtain independent experimental campaigns, confirm sensor timing and acquisition semantics, assess a wider range of training pressures, and predefine evaluation by independent experiment and operating condition. The results are a step toward understanding data-driven forecasting; they do not demonstrate a deployed or validated digital twin.

## Data and reproducibility

The original source data are available via the Marine and Hydrokinetic Data Repository [4]. The input archive was not modified. Analysis scripts, source hashes, per-file metrics, forecast predictions and the wave evaluation protocol are retained with this project. Check the source repository's data-use and citation terms before distributing derivatives or submitting the manuscript.

- Main forecasting analysis: `data_driven.py`
- Separate history and matched periodic comparisons: `separate_history.py`, `history_paired_evaluation.py`
- Wave protocol and analysis: `WAVE_EVALUATION_PROTOCOL.md`, `wave_evaluation.py`
- Event and post-hoc diagnostics: `events_periodic.py`, `event_traces.py`, `wave_diagnostics.py`
- Model comparisons, uncertainty and provenance: `REVISION_SUPPLEMENT.md`, `wave_supplementary_models.py`, `robustness_analysis.py`

## References

1. Sitterley KA, Binger Z, Jenne DS. Comparing constant and transient membrane transport parameters for use in wave desalination models. *Membranes*. 2025;15:243. [https://doi.org/10.3390/membranes15080243](https://doi.org/10.3390/membranes15080243).
2. Pham TS, Do T-H, Do P. Temporal convolutional network-based approach for forecasting fluctuations differential pressure in reverse osmosis systems. *Annual Conference of the PHM Society*. 2024;16(1). [https://doi.org/10.36001/phmconf.2024.v16i1.4144](https://doi.org/10.36001/phmconf.2024.v16i1.4144).
3. Es Sellami S, Taleb A, El Hachoumi M, Es Sellami A. Drift-aware digital-twin readiness for two-stage reverse osmosis: plant-scale time-aware machine learning and operating-regime validation. *Membranes*. 2026;16:328. [https://doi.org/10.3390/membranes16100328](https://doi.org/10.3390/membranes16100328). See also the [published correction](https://www.mdpi.com/2077-0375/16/11/383).
4. Sitterley K, Jenne S, Binger Z. Experimental Wave Desalination Data with Variable Feed and Pressure Input [dataset]. National Renewable Energy Laboratory, Marine and Hydrokinetic Data Repository; 29 July 2025. [https://mhkdr.openei.org/submissions/649](https://mhkdr.openei.org/submissions/649). **[Verify exact reuse terms before redistribution.]**
5. Li M. Physics-guided machine learning of feed-channel memory for transient reverse osmosis flux prediction. *Desalination*. 2026. Journal pre-proof. [https://doi.org/10.1016/j.desal.2026.120873](https://doi.org/10.1016/j.desal.2026.120873).
