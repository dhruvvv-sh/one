# CCRO simulator — research prototype

This is a conditional control-volume model, **not a calibrated or validated digital twin**. All internal quantities use SI: s, m³, m³/s, kg/m³, kg and Pa. See [implementation architecture](../research/CCRO_IMPLEMENTATION_ARCHITECTURE.md), [verification report](../research/CCRO_MODEL_VERIFICATION_REPORT.md) and [initial simulation report](../research/CCRO_INITIAL_SIMULATION_REPORT.md).

From this directory, with Python and the packages in `requirements.txt` installed:

```sh
python -m unittest discover -s tests -v
python demo.py
python compare_nawi.py
```

`demo.py` writes an entirely illustrative scenario under `outputs/`; every input is hypothetical. `compare_nawi.py` requires the existing local NAWI Dataset 2 ZIP and uses one previously analysed training trajectory; it is a **conditional, data-forced water-balance diagnostic**, not an independent measurement of loop inventory or validation. Its two input flow channels may be below sensor range and the proxy valve state and zero discharge are unverified assumptions. Scripts overwrite their own files in `outputs/` and never modify source archives.

## Interface and constraints

`InitialState` requires volume and concentration. Each `Interval` explicitly supplies duration, mode label, feed, discharge and recirculation, feed concentration, and either externally prescribed permeate flow/concentration or a fully specified membrane closure with interface concentration and differential pressure. Discharge concentration must be explicitly supplied or `well_mixed_discharge=True` must be selected. No missing physical quantity is silently invented. Intervals define piecewise-constant input trajectories and piecewise-constant modes; mode labels **do not** automatically assign flows or represent confirmed valve feedback. A mode change is prescribed, not predicted by a controller.

`simulate` integrates volume, salt inventory and cumulative boundary transfers with `solve_ivp`. It returns concentration, cumulative permeate, explicitly specified boundary rates and balance residuals. Output samples at a mode boundary are assigned the **preceding interval**; the next sample represents the new interval. Water and salt residuals compare quantities integrated from the same RHS, so near-zero values are bookkeeping checks rather than independent validation.

The optional membrane uses solution-diffusion E5–E7 with an ideal linear osmotic coefficient supplied by the user. It treats a supplied membrane-interface concentration and pressure as constant within each interval; it does not calculate concentration polarization from loop state, pressure losses, variable temperature or reverse/zero-pressure operation. Its salt and water fluxes are not known pilot coefficients. The separate pump function reports only steady hydraulic pressure work; it does not compute electrical power. Internal recycle is recorded and checked for nonnegativity; it cancels from overall water/salt balances and does not yet modify membrane transport. There is no fouling, automatic valve/control or pipe-network model.

`python sensitivity_demo.py` reruns the illustrative demo and compares three arbitrary loop-volume scenarios. Those values are not estimated parameter bounds or a statistical uncertainty interval.

## Optional coupled membrane closure

`PerfectRejectionFilmParameters` enables a **separate** conditional membrane mode. Supply positive `area_m2`, `water_permeance_m_per_pa_s`, `osmotic_coefficient_pa_m3_per_kg`, `mass_transfer_coefficient_m_s` and an imposed `membrane_pressure_difference_pa` on the `Interval`; omit prescribed permeate and interface concentration. It recalculates membrane flux from current loop concentration at each solver evaluation. It assumes perfect salt rejection, a uniform quasi-steady film and an ideal linear osmotic law; zero forward flow is imposed below the osmotic threshold. It does not model reverse flow or infer pressure, area, k, or temperature from NAWI sensors. The pre-existing prescribed flow and fixed-interface membrane modes remain available. A changing liquid volume with externally imposed pressure is a hypothetical variable-holdup boundary, not a closed rigid pressurized-loop hydraulic model.

Run `python coupled_demo.py`, `python identifiability_demo.py`, and `python assess_data_readiness.py` for the explicitly labelled illustrative trajectory, synthetic sensitivity calculation and training-only range screen. They do not calibrate or validate the model. [Coupled-model report](../research/CCRO_COUPLED_MODEL_REPORT.md).
