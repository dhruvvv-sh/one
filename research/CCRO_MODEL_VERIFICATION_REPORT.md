# CCRO structural verification report

12 December 2026. This report concerns mathematical/software verification only. It is not parameter calibration, an experimental accuracy claim or independent pilot validation. Source equations and assumptions: [governing equations](CCRO_GOVERNING_EQUATIONS.md), [implementation architecture](CCRO_IMPLEMENTATION_ARCHITECTURE.md).

## Method and results

Command, from `CCRO_SIMULATOR/`: `/opt/miniconda3/bin/python3 -m unittest discover -s tests -v`. Environment: Python 3.13.13, NumPy 2.4.0, SciPy 1.18.0. Eight tests passed on 12 December 2026:

1. Constant-volume, fixed feed/permeate, zero discharge with prescribed concentrations reproduces the analytically linear salt-inventory increase and cumulative permeate.
2. Variable-volume case with independently prescribed outlet concentrations reproduces analytically linear volume and salt mass.
3. Well-mixed drainage at constant volume reproduces an independent exponential concentration solution.
4. Changing internal recirculation alone leaves total balances unchanged; prescribed mode switches preserve state and unique output timestamps.
5. Missing discharge closure, empty loop and excessive prescribed salt removal raise errors.
6. Membrane solution satisfies the chosen water/solute closure and permeate advection identity to the test tolerance with supplied hypothetical parameters.
7. Membrane output can be used as an interval forcing with explicitly given pressure and interface concentration.
8. Hydraulic pump work equals the independent `Q ΔP` result and rejects negative pressure rise.

The illustrative scenario produces maximum absolute internal water and salt bookkeeping residuals of approximately 1.6×10⁻¹⁷ m³ and 4.0×10⁻¹⁷ kg respectively in this environment. These compare states and integrated boundary rates computed by the same ODE solver; they are necessary numerical checks, not independently measured conservation or proof of physical validity. The simulator also aborts on nonpositive volume or sufficiently negative salt state. Tests cover representative limits, not all possible stiffness, event timing, overflow, measurement noise or parameter uncertainty. No tests validate the assumptions of a well-mixed vessel, ideal osmotic coefficient, supplied membrane-interface concentration or pressure/flow boundaries against the NAWI pilot.

## Calibration and experimental evaluation separation

**Calibration:** none. The demonstration inputs are invented solely to test the calculation.

**Experimental evaluation:** [initial simulation report](CCRO_INITIAL_SIMULATION_REPORT.md) documents one previously used Dataset 2 training trajectory and a conditional water-balance calculation. The experiment has no independent loop-volume measurement, calibrated salt concentration or confirmed discharge-flow routing; the model cannot be quantitatively validated with that calculation. The consumed joint-pump stress-test set was not used.

Further verification should include sensitivity to solver tolerances and time resolution for the specified use case, independent benchmark datasets, additional limiting cases and explicit parameter uncertainty. Experimental calibration and validation require the measurements in [instrumentation requirements](CCRO_INSTRUMENTATION_REQUIREMENTS.md).
