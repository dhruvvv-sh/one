# Desalination digital twin: paper extraction and research plan

Date: 11 December 2026. Scope: research and architecture only; no model implementation is proposed as validated by this report.

## 1. Source and evidence conventions

Primary source: Y. Lee et al., “Process modeling and simulation of an SWRO desalination plant: case study of Gijang SWRO desalination plant in Korea,” *Desalination and Water Treatment* 157 (2019), 266–273, [doi:10.5004/dwt.2019.23666](https://doi.org/10.5004/dwt.2019.23666), supplied PDF, pp. 267–273. Equation numbers below refer to this paper; page numbers are printed journal pages. Equations are transcribed as printed, including suspected defects. “Not reported” means not specified in this paper; it does not establish that the authors did not possess it. Interpretations and proposed work are explicitly marked. This paper describes an operator-training simulator, not an already deployed, live-synchronized digital twin.

The reference configuration is not a simple DAF → DMF → UF series: Fig. 4 and p. 270 describe parallel **DAF → UF → RO** (2 MIGD) and **DAF → DMF → cartridge filter → RO** (8 MIGD) lines, with two-pass RO. A pressure exchanger serves the 8 MIGD line and a turbocharger the 2 MIGD line (p. 267). The ERD equations published are for an isobaric exchanger, not an explicit turbocharger model. The pilot's actual topology must be established separately.

## 2. Transcription of governing equations and terminology

All units below are proposed coherent SI units unless explicitly stated as paper units. Symbols reused by the paper have local meaning. Numerical coefficients and calibrations are not supplied unless identified. Variables described as concentration require a consistent mass/volume or mass/mass basis; the paper does not consistently specify this. Equations in isolation do not constitute complete executable models.

### 2.1 DAF (p. 268, Eqs. 1–2)

```text
C_n = K_b C_0 G / K_a                                      (1)
G = sqrt(P / (mu V))                                       (2)
```

- `C_0`, `C_n`: influent and effluent suspended solids concentration (e.g. kg/m³); `K_a`, `K_b`: collision and breakup constants; units and values not given; `G`: velocity gradient (s⁻¹); `P`: dissipated power (W); `mu`: dynamic viscosity (Pa·s); `V`: basin volume (m³).
- Inputs: solids concentration, viscosity, dissipation and basin size, collision/breakup parameters. Output: effluent TSS. The paper describes coagulation/flocculation, a nominal 10% effluent recycle, roughly 5 bar saturator pressure and 10–100 μm bubbles (p. 267); it does not supply dynamic saturation, recycle, flow-loss or air-transfer equations. The formula is an algebraic model, not a separately demonstrated dynamic DAF model. It does not itself determine outlet flow, pressure, TDS or temperature.

### 2.2 DMF (p. 269, Eqs. 3–9)

```text
C = C_0 exp[-(3/2)((1-epsilon)/d_c) alpha eta L]           (3)
eta = 4 N_Pe^(-2/3) + (3/2) N_R^2 + N_G                 (4)
N_Pe = u_star d_c / D_p                                    (5)
N_R = d_p / d_c                                            (6)
N_G = U_p / u_star                                         (7)
D_p = k_B T / (3 pi mu d_p)                               (8)
U_p = g (rho_p-rho_f) d_p^2 / (18 mu)                    (9)
```

- `C_0`, `C`: inlet/outlet particle concentration (kg/m³); `epsilon`: bed porosity (dimensionless); `d_c`: spherical collector diameter (m); `alpha`: sticking coefficient (dimensionless); `eta`: single-collector efficiency (dimensionless); `L`: filter depth (m); `N_Pe`, `N_R`, `N_G`: Peclet, interception and gravity numbers (dimensionless); `u_star`: approach velocity (m/s); `D_p`: particle diffusivity (m²/s); `d_p`: particle diameter (m); `U_p`: particle settling velocity (m/s); `k_B`: Boltzmann constant (J/K); `T`: absolute temperature (K); `mu`: dynamic viscosity (Pa·s); `g`: gravitational acceleration (m/s²); `rho_p`, `rho_f`: particle and fluid density (kg/m³).
- Inputs: inlet particle concentration, flow/approach velocity, temperature, water and particle properties, media geometry and attachment coefficient. Output: effluent particle concentration. Spherical collector, clean-bed filtration and the settling/diffusion expressions are embedded assumptions. The paper does not provide a layer-by-layer sand/anthracite composition model, a DMF pressure-loss/fouling equation, or a quantitative backwash reset law, despite plotting DMF pressure loss.

### 2.3 Cartridge filter, CF (p. 269, Eqs. 10–12)

```text
P_out = P_in - P_loss_i - P_loss_f                         (10)
P_loss_f = (rho/2)[(Q/A_i)^2 - (Q/A_f)^2]                (11)
A_f = A_i exp(-gamma_c t)                                 (12)
```

- `P_in`, `P_out`, `P_loss_i`, `P_loss_f`: inlet/outlet, initial and fouling pressure terms (Pa); `rho`: fluid density (kg/m³); `Q`: volume flow (m³/s); `A_i`, `A_f`: initial and fouled effective filter area (m²); `gamma_c`: degradation factor (s⁻¹); `t`: time (s). Inputs: flow, pressure, fluid density, area and degradation; output: pressure, effective area. No particle-removal or replacement reset equation is given.
- **Critical transcription issue:** for positive `gamma_c` and time, Eq. 11 gives a negative `P_loss_f`, and Eq. 10 then increases outlet pressure relative to the initial-loss case. This contradicts the described increasing fouling loss. Do not reverse the sign silently; verify against source/reference or authors before using.

### 2.4 UF (p. 269, Eqs. 13–14)

```text
J_v = DeltaP / [mu (R_m + R_f)]                           (13)
dm/dt = J_v A_m C_bulk                                    (14)
```

- `J_v`: volumetric permeate flux (m/s); `DeltaP = P_f - P_p`: feed-to-permeate transmembrane pressure (Pa); `mu`: dynamic viscosity (Pa·s); `R_m`, `R_f`: membrane and cake resistances (m⁻¹); `m`: accumulated cake solids mass (kg); `A_m`: membrane area (m²); `C_bulk`: bulk suspended solids concentration (kg/m³); `t`: time (s). Inputs: feed TSS, pressure, viscosity, membrane area/resistance and cake state; outputs: flux and accumulated cake mass. `J_v A_m` is volumetric permeate flow under uniform flux (derived interpretation). Retention, outlet quality, reject flow, resistance-versus-cake-mass relation and cleaning/reset/downtime are not specified. Eq. 14 represents accumulation without an explicit removal term; its applicability during cleaning is not established.

### 2.5 RO (pp. 269–270, Eqs. 15–25)

```text
dm_b/dt = F_f - F_b - F_m                                 (15)
dm_p/dt = F_m - F_p                                       (16)
dC_b/dt = [F_f(C_f-C_b) - F_m(C_m-C_b)] / m_b            (17)
dC_p/dt = [F_m C_m - F_p C_p] / m_p                       (18)
J_v = A_t (DeltaP - sigma Deltapi)                         (19)
J_s = B_t DeltaC + (1-sigma) C_bar J_v                     (20)
Deltapi = (N_ion/M_W) R_g T_a C_w                          (21)
A_t = A_1(t) exp[a_T1 (T-T_ref)/T]                         (22)
B_t = B_1(t) exp[a_T2 (T-T_ref)/T]                         (23)
A_1(t) = A_0 exp[-psi t + (psi-gamma)t_c + gamma t_r]      (24)
B_1(t) = B_0 exp[-psi t + (psi-gamma)t_c + gamma t_r]      (25)
```

- `m_b`, `m_p`: brine- and permeate-channel inventories (kg); `F_f`, `F_b`, `F_m`, `F_p`: feed, brine, transmembrane and permeate mass flow (kg/s, required for Eqs. 15–16); `C_f`, `C_b`, `C_m`, `C_p`: corresponding feed, brine, membrane and permeate solute concentrations; `t`: time (s). To make the balances dimensionally consistent when inventories are mass, concentration must be mass fraction; the paper calls them TDS concentrations but does not specify the balance basis. The conversion to reported mg/L requires density and a defined convention.
- `J_v`: volume flux (m/s); `J_s`: solute mass flux (kg/(m² s), if concentration is kg/m³); `A_t`: water transport coefficient (m/(s Pa)); `B_t`: solute transport coefficient (m/s); `DeltaP`, `Deltapi`: transmembrane hydraulic and osmotic pressure (Pa); `sigma`: reflection coefficient (dimensionless); `DeltaC`: transmembrane concentration difference; `C_bar`: arithmetic average concentration. Directions and concentration bases must be defined consistently before use. Connecting fluxes to mass flows requires area, density and solute conventions; those closures are not fully supplied.
- `N_ion`: number of ions; `M_W`: molecular mass (kg/mol); `R_g`: universal gas constant (J/(mol K)); `T_a`, `T`, `T_ref`: absolute and reference temperatures (K); `C_w`: concentration at membrane surface. Paper assumes `C_w = 1.6 C_bulk` for concentration polarization; it does not provide an ion-composition model for seawater TDS. Eq. 21 is printed as an osmotic pressure difference but only one concentration appears, so the permeate-side convention requires clarification.
- `A_0`, `B_0`: initial transport coefficients; `A_1(t)`, `B_1(t)`: time-dependent coefficients before temperature correction; `a_T1`, `a_T2`: temperature factors (dimensionless); `psi`: degradation factor and `gamma`: performance decay factor, according to p. 270 text (s⁻¹). `t_c`, `t_r` appear in Eqs. 24–25 but are not defined in the paper; their event meaning and origin require reference [7] or author confirmation. The same exponential is printed for both coefficients; physical implications and parameter signs require verification, not substitution.
- **Balance concern:** expanding the total solute balance implied by Eq. 16 yields a concentration derivative with an additional inventory-change term if `C_p` is a mass fraction in a varying inventory. Eq. 18 as printed does not include that term. It may rely on an unstated constant-inventory condition; verify before implementation. The paper mentions momentum balance but does not print a corresponding equation, pressure-loss law, module segmentation, initial conditions, or numerical solver details.
- Inputs: feed flow, pressure, TDS, temperature, membrane and channel properties and initial states; outputs in principle: permeate/brine flows, TDS and states, contingent on missing closures. Two-pass routing and partial second-pass treatment require the actual plant flowsheet and operating constraints.

### 2.6 ERD (p. 270, Eqs. 26–29)

```text
F_isw + F_osw = F_ibr + F_obr                              (26)
F_osw = F_p (1/R_m - 1) - (F_ibr - F_osw)               (27)
C_osw = C_isw (1-R_mix) + C_ibr R_mix                     (28)
R_mix = (C_osw-C_isw)/(C_ibr-C_isw)                       (29)
```

- `F_isw`, `F_osw`, `F_ibr`, `F_obr`: seawater-in, seawater-out, brine-in and brine-out flow rates (units must be consistent); `F_p`: RO permeate flow; `R_m`: RO recovery, distinct from UF membrane resistance; `R_mix`: mixing fraction; `C_isw`, `C_osw`, `C_ibr`: respective ion concentrations. Inputs: branch flows, concentrations, recovery, and mixing; outputs intended: outlet flows and concentration. All ratios dimensionless.
- **Critical transcription issues:** Eq. 26 sums both seawater inlet and outlet on one side despite their stated directions, and Eq. 27 has `F_osw` on both sides and cancels, giving a constraint rather than determining it. Eq. 29 restates Eq. 28 when denominator is nonzero. These equations do not close the device. No pressure-transfer efficiency, leakage, shaft/electrical power or turbocharger equations are supplied. Do not compute energy recovery from these equations without separately sourced assumptions and equipment data.

## 3. Integration, controls and missing closure

The paper joins unit models via input/output ports in MATLAB/Simulink and applies actual plant design values (p. 270); it explicitly omits pipelines, valves and tanks and the pressure drops they introduce. Fig. 3 lists flow, pressure, temperature, TDS and TSS as exchanged variables. Unit connectivity alone does not identify the authors' solver, signal ordering, mass/energy closure, time step, event implementation, split fractions, or parameter table.

Reported operational scenarios are simulation logic, not necessarily identified physical laws: UF backwash near 1 bar differential pressure and chemically enhanced backwash after 30 backwashes; approximately 30-minute UF filtration; DMF backwash around 1,440 minutes; CF replacement at roughly three months or 1.5 bar differential pressure; RO CIP near 3 bar differential pressure and replacement when cleaning is ineffective (pp. 270–272). The paper does not quantify event recovery, duration, chemical consumption or the governing DMF/RO differential-pressure trajectories. Thresholds are reference-plant examples, not pilot operating limits.

For a future model, explicitly define directed stream ports, split/mix mass and solute balances, pumps, pressure boundaries, first/second-pass routing, ERD coupling and controls. Resolve recycle loops simultaneously or with a converged iteration; do not assume one sequential pass is sufficient. Determine whether the resulting system is an ODE, a hybrid ODE with events, or a differential-algebraic system; SciPy's ODE solver alone does not solve a general DAE. This paragraph is a proposed architecture, not a claim that the paper specifies these details.

## 4. What the paper actually validates

Table 1 (p. 271) compares simulated process points with **design**, not independently measured pilot time series. Raw feed was 4,213 m³/h and 34,458 mg/L at 25 °C. Total permeate was 1,905 versus 1,914 m³/h (absolute relative difference 9/1,914 ≈ 0.47%); product TDS was 149.0 versus 149.1 mg/L. These are useful design-point benchmarks, not proof of out-of-sample operating accuracy. At the 8 MIGD first-pass feed the table reports design 3,337 versus model 3,203 m³/h; assess discrepancies across the table rather than only the aggregate. Simulated RO SEC is approximately 3.55 kWh/m³ compared with a projected 3.6 kWh/m³ (p. 273); the exact accounting boundary and calculation are not provided. Figures 5–7 show simulated fouling/cleaning and seasonal trends, not measured time-series overlays or reported uncertainty. No independent test period, error distribution, calibration method or uncertainty analysis is presented.

A reproducible validation program should predefine instrument and power boundaries, quality flags, steady-state and transient operating windows, calibration/test separation, uncertainty and acceptance criteria. Compare flow, pressure, TSS/TDS, temperature and power at matching locations with units and timestamps; include mass and salt balance residuals, MAE/RMSE/bias and events/seasonal regimes where data permit. Separate code verification, matching design points, calibration, and genuinely independent plant validation. Do not claim validation using generated baseline values or the same observations used to fit parameters.

## 5. Workspace inventory and evidence limits

- `README.md` describes existing MATLAB/Simulink and modular prototypes. The fixed-condition baseline, illustrative membrane-transport example, and empirical dynamic example are explicitly not validated plant models. Existing serial/parallel implementations must not be equated to the paper's topology or equations without a line-by-line audit.
- `data/SWRO_Baseline_Inputs.csv`, `data/SWRO_Baseline_Reference.csv` and `baseline/SWRO_Baseline_Results.csv` contain baseline inputs/reference/output values, not evidence of independent measurements. For example, the local reference total permeate of 1,911.54 m³/h differs from both paper table values; its origin and scenario must be checked before comparison.
- `data/external/` currently includes Kaggle CSV, six NAWI archives plus metadata, and a TU Delft archive. Their provenance, licenses, channel definitions and correspondence to this specific pilot require verification. `data/external/README.md` reports missing timestamps and questionable balance/constant energy for the Kaggle data, and describes the other sources as partial pilot experiments; none should automatically be treated as this plant's validation dataset. No full audit of every archive was performed for this report.
- Files already modified in the working tree were left untouched. No simulation was run and no parameter was calibrated for this report.

## 6. Technology assessment and proposed architecture

| Responsibility | Recommendation | Limits |
|---|---|---|
| Equations and unit models | Python modules, NumPy; document every equation, basis, source and parameter provenance | Python is a language; physical fidelity comes from validated equations and inputs, not the language. |
| Continuous numerical simulation | SciPy integration (`solve_ivp`, including stiff methods where justified), nonlinear root solving, NumPy arrays | Test stability and conservation; general DAEs or complex hybrid systems may require a dedicated DAE solver. |
| Process and physical simulation | Explicit first-principles mass, solute, momentum and energy models coupled to suitable numerical solvers | Specialized CFD/FEM software is separate if high-fidelity fluid or structural analysis is later required; neither CAD geometry nor SimPy supplies those physics. |
| Cleaning/maintenance sequencing | Event handling in the continuous solver initially; SimPy optionally for complex discrete schedules and shared resources | SimPy is discrete-event simulation, not a continuous fluid-physics solver; hybrid synchronization must be designed and verified. |
| Plots and results | Matplotlib, with recorded inputs and versioned outputs | A plot alone is not validation. |
| 3D geometry | Optional CadQuery for parametric CAD and exported geometry; later connect a viewer | CadQuery is a geometry toolkit; it does not natively supply the desalination process equations, numerical process solver, CFD or FEM. External solvers and explicit coupling would be needed. Defer 3D until validated models justify it. |
| Integration and ML | Python orchestration with typed stream contracts, units, versioned parameters/configurations, quality-controlled historical data and a separate prediction pipeline | Live synchronization, timestamps, observability, failure handling and security would be required for a deployed digital twin. |

References: [CadQuery introduction](https://cadquery.readthedocs.io/en/stable/intro.html), [SciPy `solve_ivp`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html), [SimPy documentation](https://simpy.readthedocs.io/en/latest/), [NumPy documentation](https://numpy.org/doc/stable/), [Matplotlib documentation](https://matplotlib.org/stable/).

Suggested logical layers: (1) source data and metadata, (2) unit definitions and SI conversions, (3) independent DAF/DMF/CF/UF/RO/ERD/pump modules with explicit states and interfaces, (4) network topology and split/mix/recycle constraints, (5) solver and event coordination, (6) calibration and independent validation, (7) separately versioned ML predictions, and (8) reporting and eventually an optional geometry UI. Streams should represent volume or mass flow with an explicit basis, pressure, temperature, dissolved and suspended concentrations, and timestamps when measured; state and equipment parameters belong to their respective units. Define units at boundaries and ensure volume-to-mass conversion uses appropriate density. Store sources, uncertainty, validity ranges and calibration provenance per parameter. Preserve existing MATLAB prototypes until a documented comparison establishes what is reusable.

## 7. Separate ML track: future work, no dataset fitting yet

1. Inventory provenance, permissions, timestamps/time zones, sensor units, sampling cadence, equipment tags, operating modes, maintenance and quality flags; align only information actually available at prediction time. Separate startup, shutdown and missing sensor states; retain raw data and an audit log.
2. Inspect duplicates, gaps, drift, outliers and balance violations; investigate causes. Fit imputers and scalers only on training data. Produce EDA with missingness, distributions, temporal plots, lagged relationships and operating regimes; report sample size and uncertainty, not causal claims from correlations.
3. Define separate targets and horizons: water production as flow or volume over a specified future interval; pump electricity as measured kW or energy kWh over a defined interval and equipment boundary. Exclude downstream measurements and derived variables containing the target; for example, same-interval production derived from feed × recovery is leakage if either value embeds the measured target. Document sensor availability latency.
4. Engineer physically motivated features from past-only flow, pressure, temperature, salinity, turbidity, pump speed/status and maintenance history, plus appropriately lagged rolling features. Compute rolling windows causally and exclude the target forecast interval; split by time before fitting transformations and constructing train-dependent statistics.
5. Start with persistence/seasonal persistence where applicable, simple linear or regularized regression, then tree-based regression if sufficient data. Compare water and energy targets separately with a held-out chronological final test set and rolling-origin validation on training history; add a gap/embargo when overlapping target or lag windows could leak. Group dependent runs and equipment where appropriate, avoiding random row splits on autocorrelated observations. Fit every preprocessing step inside each training fold.
6. Report MAE, RMSE and bias in physical units, plus metrics by operating regime, prediction horizon and baseline; evaluate missingness, drift and residuals. Avoid MAPE near zero. No numerical performance claims until data and test protocol exist.
7. Optimization is only feasible after adequate coverage of controllable settings, quality and equipment constraints, and reliable measured energy; predictive correlation is not evidence of intervention effect. Quantify uncertainty and out-of-distribution conditions, consider confounding and closed-loop controls, and use validated physics and bounded offline scenario analysis before any operational recommendation. Fixed recovery cannot identify an energy/production optimum.

## 8. Information and data needed before implementation

**Highest priority:** pilot P&IDs and exact topology (parallel/series, two-pass split, recycle and ERD type); flow direction, flow meters and pressure boundaries; equipment and membrane datasheets, active areas/counts, pump and ERD curves and efficiencies; design conditions, parameter values, source and uncertainty; raw timestamped historian data with units and tag dictionary; independently measured flows, pressures, temperatures, TSS/turbidity, feed/brine/product salinity or conductivity-to-TDS method, quality specifications, pump electrical power and total energy meter boundaries; and operating logs for startup, backwash, cleaning, replacement, downtime and setpoint changes.

**Research closure:** original references [2]–[8] and/or authors' clarification on CF Eq. 11 sign, ERD Eqs. 26–27, RO Eq. 18, definitions of `t_c` and `t_r`, same-sign transport degradation, osmotic pressure basis, missing UF cake resistance and DMF/RO pressure dynamics. Obtain actual initialization, control, solver details, design tables and test conditions if available. A separate defensible closure may be introduced later only with clear citation, rationale, parameter identification and validation.

**Experimental design:** sufficient operating range and independent temporal holdout, calibrated sensors, synchronized sample rates, equipment states and settings, lab/online quality samples, maintenance and weather/feed conditions, uncertainty estimates and permissions. Establish production and energy target horizons and acceptance criteria with the research team; check whether the supplied external datasets are relevant and legally reusable.

## 9. Incremental gates

1. Complete source/reference reconciliation and pilot data inventory; approve the actual flowsheet and a parameter/measurement register.
2. Specify each independent unit and explicit assumptions; verify dimensions and conservation before coding.
3. Implement and test units incrementally against published or independently computed benchmarks; identify non-identifiable parameters.
4. Couple the verified units, including branches and recycle convergence, with documented control and event logic.
5. Calibrate on designated data and validate against independent periods, with uncertainty and limits.
6. Develop and compare the leakage-safe ML pipelines separately; publish data and model provenance.
7. Integrate predictions and investigate constrained offline optimization only when accuracy, observability and data coverage support it. Add a 3D view only when it serves a demonstrated research need.
