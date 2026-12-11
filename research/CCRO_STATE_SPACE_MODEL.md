# Proposed CCRO hybrid state-space model

11 December 2026. This document specifies a **conditional, incompletely closed** model; see [governing equations](CCRO_GOVERNING_EQUATIONS.md) and the numbered references in [literature review](CCRO_LITERATURE_REVIEW.md). No simulation has been implemented or calibrated.

## Candidate states, inputs and outputs

| Symbol | Role | Unit | Status |
|---|---|---|---|
| `V` | pressurized-loop liquid volume | m³ | Dynamic state in compressible/variable-holdup version; unknown volume/pressure relation. Under a testable incompressible rigid-loop assumption it is constant parameter `V_0`, not a free dynamic state. |
| `M_s=VC` | loop dissolved-solute mass | kg | Dynamic state; derived concentration `C=M_s/V`. Direct dissolved salt inventory not measured. |
| `z` | physical or latent operating mode `F,D,U` | dimensionless | Hybrid discrete state; logged valve label is a proxy, not independent feedback. |
| `T`, `n_f`, `n_r`, pump/valve states | temperature, actual pump speeds/actuator states | K, s⁻¹, as applicable | Conditional states if dynamics needed; feed T is logged; no confirmed speed or valve-position feedback. Treat as time-dependent inputs only if measured and justified. |
| `Q_f,Q_d`, `C_f`, `T`, pressures, command `u` | boundary forcing | m³/s, kg/m³, K, Pa, dimensionless | Can be measured/known inputs only where sensor location, calibration, time and physical boundary are confirmed; actual discharge measurement is uncertain. Command is not speed. |
| `Q_p,C_p,Q_r,P_m,P_p` | algebraic outputs/unknowns | m³/s, kg/m³, Pa | Observed channels may exist, but independent permeate pressure, routing and concentration calibration are not assured. A flow used as input cannot simultaneously count as an independently predicted output. |
| `A_m,A_w,B_s,k,V_0`, pump parameters | physical/effective parameters | m², m/(Pa s), m/s, m/s, m³, mixed | Candidate values and identifiability are addressed separately. No numerical values are assumed. |

## Differential-algebraic form

For `x=(V,M_s)`, `C=M_s/V` and a known mode/boundary trajectory, conservation E1–E2 gives:

```text
x_dot = [Q_f-Q_p-Q_d,  Q_f C_f-Q_p C_p-Q_d C_d]^T     (S1)
0 = g(x, a, u, z; theta)                               (S2)
y = h(x, a, u, z; theta) + measurement_error           (S3)
z_plus = G(z, event signals; theta_z)                   (S4)
```

`a` contains the algebraic membrane flux, interfacial/permeate concentration and hydraulic flow/pressure variables; `u` is the observed boundary/control input vector; `theta` is the model parameter set. `g` must include E5–E9, pressure/flow and pump curves, permeate boundary and mode-specific valve routing if those equations are adopted. Neither `g` nor observation map `h` is presently fully specified. `G` is an unresolved event/guard function, not a runnable control law. Mode unknown is allowed and must not be treated as a known F or D event.

For an exploratory **forced-balance** setting, all `Q_f,Q_p,Q_d,C_f,C_p,C_d` are supplied independently and initial `V,M_s` are known; S1 is a conservation calculation, not a forward prediction of these inputs. For a rigid, well-mixed filtration candidate `Q_d=0`, `V=V_0`, `Q_f=Q_p`, E1 imposes an algebraic constraint and `dC/dt=Q_p(C_f-C_p)/V_0`. Treating both logged flows as exact will generally violate this relation due to sensor error, storage, unmodelled flows and location mismatch; use reconciliation with uncertainty rather than silently modifying records. A measured conductivity can only observe `C` through an independently calibrated `κ(C,T)` mapping; using an unidentified conversion simultaneously with unknown V or membrane parameters may render the states unobservable.

## Initial and boundary conditions

Provide measured/verified `V(t0)>0`, `M_s(t0)=V(t0) C(t0)`, initial mode and any additional dynamic states, with units, uncertainty and timestamps. Specify `Q_f(t)`, feed composition/temperature, permeate backpressure or external circuit, actual discharge state and pressure, and speed/control signals at compatible time intervals. For a pressure/flow network, select a physically consistent set of boundary pressures or flows; prescribing both an incompatible flow and pressure can overconstrain it. Permeate concentration or pressure must not be assumed from a sensor outside the range of calibration. Include valve change delays and startup/drain interruptions only when documented.

## Numerical form and verification gate

With prescribed forcings and a known, fixed volume, the salt balance is a nonautonomous ODE. Coupling E5–E8 and pump/network laws creates nonlinear algebraic closures; with constraints or variable pressure storage it may be a DAE. Establish structural closure and initial consistency before choosing an ODE vs DAE method. Piecewise integrate at **verified** events, handle discontinuities without interpolating across gaps, and enforce conservative mode transitions. For any future implementation, verify dimensions, mass/salt conservation under manufactured cases, zero-permeation limit, constancy of total salt under specified closed boundaries, positive inventory, solver tolerance convergence, and tests against an independent analytical forced-balance solution. Validation against measurements and physical identifiability are separate later gates.
