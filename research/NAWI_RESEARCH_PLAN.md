# Research direction: reliable production in a closed-circuit RO pilot

## Candidate question

Can models trained on controlled pump perturbations predict production and
pump-energy use on held-out experiments, and can uncertainty estimates identify
conditions where those predictions are unreliable? A subsequent simulation study
could compare a production-target strategy with a cautious strategy that accounts
for prediction uncertainty. Novelty is a hypothesis to be checked against prior
work, not an established claim.

## Evidence and boundaries

The [NAWI dataset](https://doi.org/10.7481/1963162) documents a pilot-scale
closed-circuit RO (CCRO) system. Dataset 2 includes separate feed-pump,
recirculation-pump and joint perturbations, as well as a no-perturbation run.
Its README describes NaCl-only feed, approximately 12 mS/cm influent
conductivity, and filtration followed by drainage; it documents a glitch in
`1_HP_12_CP_50_HPwave`. Dataset 4 includes nine sinusoidal pump-perturbation
runs and two sets of closed-loop setpoint step-change experiments. These are
different operating regimes and must not be treated as interchangeable.

The files contain time, flow, conductivity, pressure, and pump-power columns;
Dataset 2 labels power consumption as approximate. The meaning and calibration
of Dataset 4 power-draw channels and the boundary of its specific-energy column
need verification. In a preliminary inspection of Dataset 4 open-loop Dataset1,
reject pressure was missing in every row, and specific energy contained infinite
values during zero-production conditions. This is a sample, not an audit of all
files. The metadata describes sensors and pumps, but a full process and
measurement-boundary audit is still required. These experiments do not validate
an entire seawater plant or other feed chemistries.

## Proposed experiments

1. Inventory each run, its controls, mode transitions, sampling intervals,
   missingness, power channels and known anomalies. Keep startup, filtration,
   drainage and shutdown separate. Resolve conflicting README run numbering
   before assigning experimental categories.
2. Define prediction horizons and inputs available at decision time. Evaluate
   persistence, a simple linear dynamic model and a nonlinear dynamic model.
   Predict permeate flow and the two pump-power channels. No future sensor values
   or experiment labels that disclose the target may enter the predictors.
3. Split by whole experimental run; reserve entire runs for final testing. Report
   performance across separate operating regimes and, if justified, across
   campaigns. Use run-level uncertainty intervals and test their coverage on
   held-out runs. A random row split would overstate generalization because
   neighboring readings are correlated.
4. Calculate pump-only energy per unit production as integrated pump energy
   divided by integrated permeate volume over matched intervals; convert
   L/min to m3/h and account for actual sample intervals. Treat low or zero
   production explicitly. Confirm power sensor/calculation semantics before
   calling this measured electrical energy. State excluded auxiliaries.
5. Only after validation, investigate simulated production-target decisions
   within the observed operating range. Compare an ordinary strategy with a
   cautious one under the same assumptions and report predicted output, energy,
   constraint violations and uncertainty. Historical open-loop trajectories
   alone do not validate an unobserved counterfactual or closed-loop controller.

## Review and validation gates

The original project already studied model predictive control and optimization,
and the repository includes additional conventional operation, extremum-seeking,
MPC and Bayesian-optimization datasets. Review those works and datasets before
claiming a novel contribution or choosing baselines. Investigate access, license,
sample independence, sensor calibration, process layout and water-quality limits.
Perform an external or prospective validation if available. The project may lead
to a useful negative result; no publication or performance gain is guaranteed.

## Additional control experiments received

- Dataset 1 contains one approximately three-hour conventional feedback run;
  its README states approximately 12 mS/cm influent and NaCl-only water.
- Dataset 3 contains extremum-seeking sequences optimizing SEC plus a weighted
  specific brine cost. Its README describes linked experiments with different
  feed conductivities and cost weights; controller state carries between runs.
  The README also gives an apparently conflicting 12 mS/cm general note, so
  verify actual feed readings and experiment documentation before analysis.
- Dataset 5 tests MPC for integral SEC. Its experiments change feed conductivity,
  parameter updating and constraints. Exp4 does not update parameters, while
  Exp1 and Exp2 do; differences beyond adaptation must be controlled for before
  attributing outcomes to model updating.
- Dataset 6 contains Bayesian optimization sequences using the same stated
  SEC-plus-weighted-brine-cost objective as Dataset 3, with differing feed
  conditions and sequential carryover.

These runs are observational records of different policies, not randomized
head-to-head trials. Compare matched conditions only after checking feed,
recovery, equipment, time and measurement boundaries. Run/sequence IDs may
not be statistically independent when controller state carries across files.
This is a README-level review, not a completed measurement or quality audit.

## Independent fluctuating-operation dataset

The TU Delft archive in `data/external/tu_delft/` offers a candidate external
test of dynamic RO response at seawater-like salinity. Its laboratory unit,
membranes, feed, control and measurement definitions differ from the NAWI CCRO
pilot. Cross-dataset transfer is a research question, not established validation;
first verify provenance, reuse terms, channels and experiment segmentation.
