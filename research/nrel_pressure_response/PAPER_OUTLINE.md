# Working paper outline: forecast transfer under changing RO pressure

Status: research outline, not a submission-ready manuscript. Literature search is targeted and non-exhaustive; novelty and suitable venue are unverified. No validated digital twin, causal mechanism, field benefit, or external-plant generalization is claimed.

## Working title

Short-term permeate-flow forecasting across pressure patterns in an experimental reverse-osmosis system

## Research question

How do short-term data-driven permeate-flow forecasts and the usefulness of recent pressure/flow readings change when models trained on controlled pressure ramps are evaluated on other pressure patterns?

## Tentative contribution

An explicitly bounded same-apparatus comparison across ramp, sinusoidal, and wave-derived experimental pressure profiles; comparison with persistence and, where the period is known and history is available, a seasonal baseline; matched feature-history ablations; and descriptive examination of transitions and pressure-range shift. This is a proposed contribution, not evidence of priority or a claim that machine learning is better than a baseline.

## Relationship to prior work

- [Sitterley, Binger and Jenne, 2025](https://doi.org/10.3390/membranes15080243) use this same experimental source to assess constant versus pressure-dependent membrane transport parameters, comparing simulation with ramp observations. The present work asks about causal short-horizon statistical forecasts across pressure patterns, rather than reproducing their transport-parameter study. It remains necessary to check all related work and dataset-associated papers before claiming novelty.
- [Pham, Do and Do, 2024](https://doi.org/10.36001/phmconf.2024.v16i1.4144) forecast RO differential-pressure dynamics using neural sequence models and a Carlsbad plant dataset. It supports the relevance of temporal RO forecasting, but uses a different target and experimental context.
- [Drift-Aware Digital-Twin Readiness for Two-Stage Reverse Osmosis, 2026](https://www.mdpi.com/2077-0375/16/10/328) studies time-aware ML and operating-regime validation on plant-scale data. Review the full article and protocol before asserting any distinctness; temporal generalization and RO ML are not new.

## Proposed structure

1. Introduction: operational pressure variation, short-term permeate forecasts, transfer and baselines; distinguish prediction from causal process identification.
2. Data: NREL apparatus, synthetic NaCl feed, 0.25 s nominal sampling; sources, channels, timing, measurement limitations, experiment groups and chronology uncertainty.
3. Methods: 5–60 s forecasts, common-origin eligibility, train on 100/200 psi ramps; define origin-only predictors, lag ablations, persistence and known-period baseline; separate exploratory ramp/sinusoid analysis and frozen wave evaluation; specify per-file metrics and avoid pooling dependent windows as replicates.
4. Results: initial cohort audit; paired ramp history comparisons; matched sinusoid periodic baseline; two-file frozen wave outcomes; descriptive transition and wave error strata.
5. Discussion: models' feature usefulness can vary with pressure patterns; history helped some ramp forecasts but failed to transfer to wave profiles. Pressure support, phase, ramp rates and experimental chronology are confounded. Known-period baseline uses privileged schedule information. Neither MAE improvement nor ablation establishes causation or operational reliability.
6. Limitations and future work: same apparatus; unknown chronology and sensor latency; only two wave profiles; overlapping windows and small number of independent experiments; tuned/reused exploratory cohorts; unknown controls and low-pressure signal validity. Seek independent campaigns and held-out waveform/pressure conditions; record independent signal timing and train-support distributions; prespecify event-level evaluation and comparison.
7. Reproducibility: source DOI/repository and data license; protocol hash, scripts, environment, archive hash, and exact model settings. Specify all cohorts and the order in which they were inspected. Check source dataset's reuse/citation terms before submission.

## Evidence and cautions

- `SEPARATE_HISTORY_REPORT.md`: paired ramp results, and matched sinusoid comparison; prior cohorts were explored repeatedly.
- `WAVE_EVALUATION_REPORT.md`: precommitted model scoring after quality screening; test is consumed, not independent.
- `WAVE_ERROR_ANALYSIS.md`: post-hoc diagnostic, not a prespecified causal test.
- Do not collapse file-level equally weighted scores, point-weighted wave scores and common-period sinusoid subsets into one table without cohort counts and definitions. Do not claim this is a CCRO study: this NREL system recycles permeate and reject to a feed tank.

## Submission readiness

Before submitting: fuller literature review; verify data availability and timing semantics; assess model robustness to alternate training conditions and leakage boundaries; preregister a new, genuinely independent evaluation if obtainable; quantify uncertainty at the level of independent experimental units, not overlapping windows; prepare figures and table captions with exact cohorts and limits. If independent data cannot be obtained, frame as a limited, exploratory single-apparatus study and seek appropriate venue guidance rather than promising acceptance.
