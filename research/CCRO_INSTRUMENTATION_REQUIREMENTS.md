# CCRO instrumentation and experimental requirements

11 December 2026. This is a tiered sufficiency proposal, not a demonstrated globally minimal sensor set: the minimum depends on whether the objective is a forced salt balance, forward permeate prediction, pump power or a full hybrid dynamic model. It follows [governing equations](CCRO_GOVERNING_EQUATIONS.md), the qualitative [identifiability assessment](CCRO_PARAMETER_IDENTIFIABILITY.md), and the existing [sensor mapping](SENSOR_METADATA.md). Each measurement requires accuracy, measurement location, calibration, synchronized timestamp, latency, uncertainty and operating-range documentation.

## Tier 0: recover existing plant information

Obtain a versioned P&ID and actual volume-boundary diagram, meter locations and units, actual valve truth table and feedback vs command distinction, LabVIEW VI 7.10 and data dictionary, actuator states/events, pump/membrane serial numbers, installed area, mode-specific routing, feed and membrane history, sensor/drive wiring, flow-meter calibration certificates and conductivity-to-NaCl calibration versus T. Obtain current-transducer model, electrical measurement boundary and transformation for both reported pump channels. Some gaps may be resolved by records rather than new instruments. Reconcile the malformed file only against authoritative schema; no speculative repair.

## Tier A: conditional salt/volume balance

At minimum for the chosen loop boundary, require:

1. Verified loop internal liquid volume or a measured pressure/volume relationship and initial inventory; boundary and leakage/flush mapping. Confirm volume of all included pressurized pipes and channels or perform a traceable fill/drain test.
2. Synchronized, calibrated external feed, permeate and discharge flow at the boundary. Verify whether the existing reject-flow meter is internal recycle or drain in each mode. Install independent discharge measurement if routing cannot establish it, and a low-flow permeate sensor covering drainage if low flow is a target. Confirm that the feed meter covers the actual 1–3 L/min regime rather than relying on the workbook's 3.78 L/min lower bound.
3. Loop/reject and feed conductivity with temperature plus laboratory NaCl concentration calibration across the observed range; independently measured permeate conductivity/concentration with adequate low range; position corresponding to the chosen bulk state. Validate that `C_d=C` and well-mixed behavior are reasonable or add spatially located measurement/transport model.
4. Timestamped, physically verified valve position and mode-change records, plus pump and flush states. Record full control state, starts/stops and data gaps. Measurements must distinguish no discharge from unmeasured discharge.

This set may enable conditional conservation checking or estimation of an effective volume if the equations and data pass identifiability and excitation tests. It does **not** establish unique membrane permeability, mass-transfer coefficient, pump efficiency or full dynamic prediction.

## Tier B: membrane transport and hydraulic pressure

Add pressure at membrane feed and concentrate outlet plus permeate backpressure (and sensor details) to characterize pressure drop and bound transmembrane driving pressure. Confirm membrane model, active area, element geometry, feed-channel volume/spacer and temperature, pressure limits, clean-water permeability and salt rejection tests. Obtain timed loop/bulk and outlet samples to constrain concentration polarization; a validated mass-transfer correlation or additional independent crossflow perturbations is needed. A representative mean/axial model and independent tests are still necessary: pressure instruments alone do not make membrane transport coefficients unique.

## Tier C: pump physics and electrical power

For each pump record calibrated suction and discharge pressure, through-pump flow, actual shaft speed or drive-frequency/shaft-speed mapping, drive command, pump curve and efficiency over operating range. Install calibrated synchronized **true active electrical power meters** with stated drive-input, motor-input or shaft boundary, voltage, current, phase and power factor as appropriate. Meter relevant auxiliaries separately. Record variable-speed motor/VFD efficiency and location; do not treat current or command percentage as electrical power without a validated conversion. Dynamic acceleration/elevation or storage corrections may be necessary.

## Experiments to make estimation possible

1. First verify sensor ranges, calibrations, P&ID and time alignment using independent reference instruments. Obtain uncertainty estimates and run-specific equipment changes.
2. Conduct clean membrane tests across varied pressure, salinity and temperature with controlled crossflow and independently measured permeate quality; collect repeated conditions, enforce safe equipment operating limits and document water quality.
3. Independently vary recycle flow/crossflow at matched feed, pressure and temperature to assess polarization and dynamic mixing; use documented setpoints and excitation, and quantify correlations between regressors. A tracer/step experiment with independently validated salt concentration can help infer effective volume and mixing, subject to the chosen model structure.
4. Record full filtration, drainage, startup, transitions and true valve timing, including high-resolution feed/reject/permeate flow, discharge, pressure, quality and power. Ensure adequate low-flow measurement. Repeat across independent days and membrane conditions; record cleaning and fouling history if long-term effects are an objective.
5. Preregister calibration and untouched prospective validation periods or an independent skid. The 13 Dataset 2 joint-pump runs were already used for stress testing and are **consumed**, not an untouched test set. Before claiming identifiability, conduct symbolic/sensitivity and practical uncertainty checks for the final model; more measurements do not automatically resolve all parameter symmetries.

No setpoint optimization, on-plant control or quantitative design recommendation follows from this plan.
