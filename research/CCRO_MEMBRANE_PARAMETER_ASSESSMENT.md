# Membrane closure and parameter identifiability

12 December 2026. No parameter has been fitted to NAWI data. Candidate relations derive from [CCRO governing equations](CCRO_GOVERNING_EQUATIONS.md) E5/E8/E9 and [WaterTAP 0D technical reference](https://watertap.readthedocs.io/en/1.3.0/technical_reference/unit_models/reverse_osmosis_0D.html). The new model chooses perfect rejection; it is not the reference paper's general SKK equation or a claim that an installed membrane rejects 100% of salt.

## Implemented predictive closure

```text
C = M/V;    Cm = C exp(J/k);    Δπ = K Cm
J = A_w (ΔP - Δπ);    Qp = A_m J;    Cp = 0
```

`J` is m/s, `C,Cm,Cp` kg/m³, `k` m/s, `Δπ,ΔP` Pa, `K` Pa m³/kg, `A_w` m/(Pa s), and `A_m` m². Derivation: E8 with Cp=0 gives `Cm=C exp(J/k)`; E9's dilute ideal osmotic relation becomes `K Cm` with K supplied, and E5 gives the implicit water-flux equation. `J=0` when `ΔP≤K C` is an explicitly imposed no-forward-flow/check-valve branch; it does not model reverse flow, salt diffusion at zero flux or polarization memory. For `ΔP>K C`, `F(J)=J-A_w(ΔP-K C exp(J/k))` increases strictly because `F'(J)=1+A_w K C exp(J/k)/k>0`; F(0)<0 and the positive root is unique. At zero salt, `J=A_w ΔP`. The film is quasi-steady and uniform, Cp is exactly zero, T effects are embedded in the caller's K, and k is constant and supplied rather than inferred from recirculation. The piecewise transition and `ΔP` are imposed; no pressure/volume feedback or membrane fouling is modelled.

## Evidence and missing inputs

| Quantity | Current evidence | Status |
|---|---|---|
| `A_m` | Chowdhury et al. report 7.9 m² BW30-4040 for a published skid configuration; the installed membrane and area for each Dataset 2 run are not independently matched. | Equipment-specific; not assumed in code or calibrated. |
| `A_w` | General equation in literature, no independently verified permeability for these archived experiments. | Equipment/condition-specific unknown; no fitted value. |
| `k` | Film and flow-dependent correlations exist, e.g. WaterTAP reference; geometry and validity for actual crossflow/transients unresolved. | Unknown in this run; cannot infer from recycle signal without verified equipment and correlation. |
| K and salt basis | Ideal NaCl form `K=iRT/M`; R and molar mass are physical constants, whereas temperature, effective dissociation/activity and correct concentration scale need evidence. | Input is explicitly supplied; ideal law is an assumption, not a verified calibration. |
| ΔP, bulk C | Feed pressure and reject conductivity are logged but do not directly supply membrane ΔP or C; permeate pressure, conductivity conversion, location and calibration are unresolved. | Required boundary/state information; cannot set from logged fields without additional justified evidence. |
| Cp | Perfect rejection sets Cp=0 in new closure. The existing fixed-interface solution-diffusion option retains caller-supplied positive salt permeance. | This is a strong model simplification, not an observed zero salt passage. |

## Structural identifiability: exact symmetry for the new closure

Even with known ΔP and C, permeate flow alone cannot separate all `(A_m,A_w,k)`. For any λ>0, transform `A_m'=λ A_m`, `A_w'=A_w/λ`, `k'=k/λ`, and `J'=J/λ`. Then `J'/k'=J/k`, so `C_m'=C_m`, the flux equation remains satisfied and `Qp'=A_m'J'=A_m J=Qp`. The same initial conditions and forcing therefore give identical water/salt trajectories in this zero-salt-passage closure. Thus all three parameters are structurally non-identifiable jointly from Qp and loop balances alone, even with ideal noise-free records, unless at least one symmetry-breaking independent measurement or parameter is supplied. This exact transformation is verified in a unit test. The simpler `(A_m,A_w)` scaling in the earlier [identifiability report](CCRO_PARAMETER_IDENTIFIABILITY.md) assumes fixed osmotic driving force; with concentration polarization and known k, that pair-only symmetry generally does not hold.

## Practical sensitivity illustration

The reproducible [hypothetical sensitivity calculation](../CCRO_SIMULATOR/identifiability_demo.py) uses nine synthetic pressure/concentration pairs and finite differences of log Qp against log parameters `(A_m,A_w,K,k)`. Its singular values are approximately 4.2253, 0.4062, 0.03313 and 7.0×10⁻¹¹. The smallest nearly-zero singular value reflects the exact symmetry; the smaller nonzero sensitivity also indicates a potentially ill-conditioned synthetic setup. [Numeric details](../CCRO_SIMULATOR/outputs/illustrative_identifiability.json). These are not derived from experimental noise, do not prove practical identifiability on NAWI data, and should not be interpreted as parameter uncertainty or a fit. Real-data practical assessment requires confirmed inputs, bounds, measurement-error model, independent calibration, and sensitivity/profile-likelihood or posterior analysis across appropriate excitation.
