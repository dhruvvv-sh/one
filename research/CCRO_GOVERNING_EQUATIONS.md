# Governing equations for a partial NAWI CCRO model

11 December 2026. These equations are a proposed framework, not a calibrated or closed simulator. Numbered citations and source-access qualifications are in the [literature review](CCRO_LITERATURE_REVIEW.md). E1–E4 and E10–E11 are our derivations of conservation or pressure work, conditional on the stated boundaries. E5–E9 are adapted candidate constitutive forms, not claims about the NAWI authors' implementation.

## Definition of a control volume

Choose a boundary around the pressurized loop, membrane feed/brine channel and internal recycle path, but exclude the feed reservoir, permeate line and external brine/flush outlet. `Q_f`, `Q_p`, `Q_d` are external feed, permeate and discharge volume flow (m³/s); `Q_r` is internal recycle through the loop (m³/s). Treat sensors as boundary measurements only after P&ID confirmation. Define total liquid volume `V` (m³), representative bulk dissolved salt concentration `C` (kg/m³), and concentrations `C_f`, `C_p`, `C_d` (kg/m³). The lumped volume formulation assumes negligible density/volume change on mixing, approximately incompressible single-phase liquid and a consistent salt basis. For non-negligible density variation use the mass-fraction equations in the earlier [partial specification](CCRO_MATHEMATICAL_MODEL.md).

```text
dV/dt = Q_f - Q_p - Q_d                                           (E1)
d(VC)/dt = Q_f C_f - Q_p C_p - Q_d C_d                            (E2)
V dC/dt = Q_f(C_f-C) - Q_p(C_p-C) - Q_d(C_d-C)                    (E3)
```

E1–E2 are total-volume and salt mass conservation; E3 follows by the product rule and E1. Units: each E1 term m³/s, each E2/E3 term kg/s. `t` is seconds. E2 assumes no external leakage, other feeds, precipitation or chemical reaction; add explicit measured terms when present. The well-mixed closure `C_d=C` is an extra hypothesis, not a measurement. `Q_r` is internal and cancels from the *overall* balance, although it affects residence time and concentration polarization. Channel axial concentration can differ from bulk, so `C_d=C` may be unsuitable during plug flow.

For constant inventory `V=V_0>0`, the added constraint is `Q_f=Q_p+Q_d`; in closed-circuit filtration with no actual discharge, `Q_d=0` and `Q_f=Q_p` (E4). These approximations require measured boundary/holdup consistency. For well-mixed discharge, E3 becomes `V_0 dC/dt=Q_f(C_f-C)+Q_p(C-C_p)`; if additionally filtration has `Q_f=Q_p`, then `V_0 dC/dt=Q_p(C_f-C_p)`. This result follows from the stated assumptions and does not imply membrane rejection is complete or concentration is constant.

## Candidate membrane closure

Solution-diffusion option adapted from [5], on a consistent volumetric-water/solute-mass basis:

```text
J_v = A_w [ (P_m-P_p) - (pi_m-pi_p) ]                            (E5)
J_s = B_s (C_m-C_p)                                                (E6)
Q_p = A_m J_v,        J_s = J_v C_p                                 (E7)
```

`J_v` m/s is volumetric permeate flux; `J_s` kg/(m² s) is solute mass flux; `A_w` m/(Pa s) water permeance; `B_s` m/s solute permeance; `P_m,P_p` Pa are representative feed-side and permeate pressures; `pi_m,pi_p` Pa are interface/permeate osmotic pressures; `C_m,C_p` kg/m³ are interface and permeate dissolved concentration; `A_m` m² is active membrane area. E7 assumes uniform flux/composition, no solute hold-up on the permeate side, and consistent `C_p` in flux and bulk; it implies `F_s,p=A_m J_s=Q_p C_p`. E5 omits σ by choosing solution-diffusion; it is not the SKK expression in [4] and need not be interchangeable with it. Reverse flux and transient permeate inventory are not specified by E7; its `J_v C_p` relation becomes ill-conditioned at near-zero flux. Physical parameter validity, averaging and sign conventions require verification.

For a steady one-dimensional concentration-polarization film with constant mass-transfer coefficient `k` (m/s), bulk `C` and no reaction, an adapted film solution [5] under the additional permeate-flux closure in E7 is:

```text
C_m = C_p + (C-C_p) exp(J_v/k)                                    (E8)
```

This is not a measured polarization factor and couples implicitly to E5–E7. It assumes a steady effective film, local or consistently averaged concentrations, nonzero `k` and representative crossflow; its validity during pump perturbation and drainage is unverified. `k` depends on geometry, diffusivity and hydrodynamics; do not treat a literature correlation as an independently measured value.

For dilute ideal single-electrolyte NaCl, candidate osmotic-pressure difference is:

```text
Δpi = pi_m-pi_p = i R T (C_m-C_p)/M_NaCl                          (E9)
```

`i` is ideal dissociation factor (dimensionless), `R` universal gas constant (J/(mol K)), `T` absolute temperature (K), `M_NaCl` molar mass (kg/mol). This is the ideal van't Hoff relation as adapted from [4] with both sides explicitly included; nonideal ionic activity, multicomponent feed, and electrolyte concentration require independent assessment. Dataset 2 README describes NaCl [2], but logged conductivity is not automatically `C`. Equation E9 is an assumption, not validated osmotic-pressure data.

## Pumps and operating modes

For each pump j with volumetric flow `Q_j` (m³/s), inlet/outlet pressures `P_in,j,P_out,j` (Pa), neglecting elevation and kinetic-energy changes:

```text
W_h,j = Q_j(P_out,j-P_in,j)                                        (E10)
W_el,j = W_h,j / (eta_p,j eta_motor,j eta_drive,j)                   (E11)
```

Power is W; efficiencies are dimensionless and must match the defined pump-to-electrical input boundary. This steady approximation omits acceleration, bypass, elevation and auxiliaries; `0<eta<=1` for that conversion only. The logged approximate kW fields cannot establish those efficiencies or energy savings without calibrated active power, location and conversion. General unknown equipment relationships are `ΔP_j=H_j(Q_j,n_j;θ_j)` and `n_j=g_j(u_j,load;θ_j)` (E12), where speed `n_j` is s⁻¹, command `u_j` dimensionless and functions/maps/parameters unknown. These are placeholders for pump-specific curves, not equations to fit blindly. Positive-displacement feed and rotodynamic recycle pumps require different manufacturer maps [2], [6]; affinity rules cannot automatically translate command into speed or load power.

A conditional positive-displacement feed-pump candidate, motivated by the ideal displacement/speed principle [9], is `Q_f = eta_v D n_f` (E12a). Here `D` is displaced volume per shaft revolution (m³/rev), `n_f` is revolutions per second (rev/s), and `eta_v` is volumetric delivery efficiency (dimensionless) under a stated operating condition. This is an adapted **candidate**, not a verified Hydra-Cell performance law: slip, diaphragm mechanics, incomplete filling, relief/bypass flow and pressure-dependent efficiency require manufacturer and test data. No measured rpm or D is established, and a percentage command is not `n_f`. An alternate centrifugal/rotodynamic similarity law for geometrically similar operating points of the recycle pump is `Q_2/Q_1=n_2/n_1`, `H_2/H_1=(n_2/n_1)^2` and `W_2/W_1=(n_2/n_1)^3` (E12b), with constant impeller size and approximate similarity/efficiency conditions [6]; H is pump head in m and W shaft power in W. These are curve scaling relationships, not claims about the actual system operating point or the diaphragm pump. The system curve and measurement limits remain necessary.

For mode `z∈{F,D,U}` (filtration, drainage, unknown), the governing balances E1–E3 hold in each mode, with mode-dependent external flows and boundary concentrations. `Q_d=0` in F is an idealization to verify, while D requires observed discharge plus potentially distributed transport. A hybrid candidate is `z^+=G(z, conductivity, thresholds, events)` (E13), but exact guard direction, state logic, hysteresis, dwell time, delay and valve feedback are unknown for each run; do not infer physical switching from recorded valve labels alone. Flux and loop states remain continuous at a mode switch unless an observed additional transfer justifies a jump. Dataset 2 README [2] gives experimental operating limits; these are not universally transferable.

## Conditions, constraints and closure status

At `t0`, specify `V(t0)>0`, `C(t0)≥0`, `z(t0)` and, when introduced, `T`, pressure, pump/actuator and fouling initial states. Supply feed flow/composition, permeate-side pressure and boundary, discharge condition, temperature and pump control trajectories, plus pressure/network, thermodynamic and transport closures. A fixed prescribed `Q_f`, `Q_p`, `Q_d` may close the balance as a **data-driven forcing exercise** but does not predict any of those flows. Do not simultaneously impose an inconsistent fixed volume and incompatible flows. Physically enforce compatible nonnegative inventories/concentrations, allowable pressure and mass conservation; do not clip raw readings or assume all flux is positive without specifying model mode.

Parameter status, measurement design, identifiability and DAE solver requirements appear in [parameter identifiability](CCRO_PARAMETER_IDENTIFIABILITY.md) and [state space](CCRO_STATE_SPACE_MODEL.md). No numerical values were calibrated or assumed in these equations.
