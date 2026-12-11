# Partial CCRO dynamic model: specification and observability

11 December 2026. This is a conditional, uncalibrated model specification, not a reconstructed full plant or a claim that these unmeasured states are identifiable. Adopt mass-fraction and mass-flow conventions to avoid density ambiguity. General conservation equations below are independent control-volume derivations, consistent with dynamic balance methodology in [1, Eqs. 15–18] and CCRO configurations in [2]; they are **not transcriptions of a NAWI author's full model**.

## Control volume and water/solute balances

Define a control volume comprising the high-pressure loop and RO feed/brine channels, excluding the feed reservoir, external concentrate discharge and permeate piping. `m` is loop solution mass (kg), `w` its well-mixed solute mass fraction (kg/kg); `F_f`, `F_p`, `F_d` are external feed, permeate and discharge mass flows (kg/s), and `w_f`, `w_p`, `w_d` their mass fractions. Time t is in seconds. With the stated boundary and no additional leakage or reaction:

```text
dm/dt = F_f - F_p - F_d                                      (1)
d(m w)/dt = F_f w_f - F_p w_p - F_d w_d                     (2)
```

For `m>0`, product rule gives `m dw/dt = F_f(w_f-w) - F_p(w_p-w) - F_d(w_d-w)` (3). If discharge is well mixed, `w_d=w`; if loop mass is constant, `F_f=F_p+F_d`. In ideal closed-circuit filtration with no discharge, this further implies `F_f=F_p`. These are conditional approximations; transient compression, leakage, mixing delay, feeds/flushes and tank routing must be represented if significant. Internal recirculation flow does not appear as a new external input, although it influences membrane crossflow and spatial concentration. In drainage, `F_d` is nonzero and equal to the metered reject flow only after the correct valve routing and sensor location are established [2]. `F` can be derived from measured volumetric `Q` only using compatible density.

Required initial conditions: `m(0)>0`, `w(0)` and any temperature, membrane and actuator states. Feed and product concentrations, mode-dependent discharge and feed trajectories, membrane flux and loop mass closure are boundary inputs; full plant conditions and parameter provenance must be specified. Validate conservation on synchronized data with uncertainty before fitting. `w` need not equal conductivity; conductivity-to-composition requires calibration and temperature compensation.

## RO permeate and pump closures

A candidate membrane constitutive relation is the paper [1, Eq. 19] `J_v=A_t(ΔP-σΔπ)`; `J_v` m/s, `A_t` m/(Pa s), pressure difference and osmotic difference Pa, reflection coefficient σ dimensionless. Under uniform flux and known active area `A_m` in m², `Q_p=A_m J_v` in m³/s. This is not executable without membrane-average pressure, both-side osmotic model and concentrations, membrane area, coefficient and validity range. [2] reports a 7.9 m² BW30-4040 membrane for its published configuration, but correspondence to every archived run requires verification; do not assume a fixed value. Logged permeate below 0.5 L/min is outside the workbook/manual stated operating range and cannot independently validate low-flow behavior.

For a pump with volumetric flow `Q` m³/s and pressure gain `ΔP` Pa, `P_h=Q ΔP` W under incompressible, negligible elevation/velocity-change conditions. `P_e=P_h/η` only if the efficiency `η` covers the explicitly defined electric-to-hydraulic boundary and is >0; these are conservation-derived proposals, not estimates from the data. The single feed pressure, unmeasured pump inlet and recycle pressure rise, unknown flow path, current-to-kW conversion and motor/VFD efficiency prevent identification of pump efficiency or true power. Pump command is not measured speed.

## Hybrid dynamics and numerical requirements

Use mode `z` for `filtration`, `drainage`, and an explicit unknown/transition state. Candidate events in [2] switch on measured conductivity thresholds, but Dataset 2 README uses its own thresholds and time limit. Use verified mode signals, event direction, hysteresis, latency, reset rules and output availability; do not substitute the later paper's thresholds. Mass-balance ODE integration would require continuous time-varying boundaries and a defined `m` or pressure/holdup relation; nonlinear hydraulic constraints can create an algebraic or differential-algebraic system. At switches retain conservation unless independently documented flows or resets justify changes. Select a numerical solver only once the complete equations and constraints exist.

## Observability and data gate

Measured/reported signals include nominal feed/permeate/reject flow, feed pressure, reject conductivity, temperature and valve/pump commands, but missing or uncertain quantities include loop volume and density, actual membrane pressure and salt transport, feed/permeate mass-fraction calibration, precise discharge flow and valve timing, pump differential pressure and true electrical power, inlet conditions and leakage. Therefore loop mass, composition, salinity inventory, membrane coefficients and pump efficiency are not all identifiable from the available channels without further assumptions, priors or measurements. Sensitivity and structural identifiability must precede fitting. This partial model can frame checks and future experiments; it does not yet support quantitatively validated mechanistic predictions.

References: [1] Y. Lee *et al.*, “Process modeling and simulation of an SWRO desalination plant,” *Desalination and Water Treatment*, vol. 157, pp. 266–273, 2019, [doi:10.5004/dwt.2019.23666](https://doi.org/10.5004/dwt.2019.23666). [2] D. Chowdhury *et al.*, “Autonomous online optimization of a closed-circuit reverse osmosis system,” *Water Research X*, vol. 26, Art. 100279, 2025, [doi:10.1016/j.wroa.2024.100279](https://doi.org/10.1016/j.wroa.2024.100279).

## Current empirical comparison

The joint-pump test used existing fitted statistical predictors and a nonnegative output projection, not the ODEs proposed here. It therefore does not calibrate or validate Eqs. (1)–(3) or establish identifiability; see [joint-pump evaluation](CCRO_JOINT_PUMP_EVALUATION_REPORT.md).
