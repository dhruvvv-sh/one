# Conditional CCRO model: illustrative sensitivity study

12 December 2026. This is a synthetic numerical experiment, **not a prediction, fit, uncertainty interval, calibration or validation of the NAWI pilot**. It extends the existing coupled simulator to ask which uncertain inputs change predicted permeate production under one deliberately simplified operating scenario. The experimental measurements are not used.

## Method

The experiment uses the existing perfect-rejection film closure and water/salt balances described in [1], [2]. For a well-mixed bulk and imposed membrane pressure difference, the closure uses `J = A_w (ΔP − K C exp(J/k))`, `Qp = Am J` with zero forward flow when `ΔP ≤ K C`. Here `C` is bulk salt mass concentration, `K` is a linear osmotic coefficient, and `k` is an assumed constant mass-transfer coefficient. Salt passage is zero. Interface and axial variations beyond this simple film approximation are not represented. These equations are modelling assumptions, not proven descriptions of the pilot; their source and conditional derivation are in [1].

The hypothetical baseline is 30 minutes of constant imposed pressure difference 1 MPa; membrane area 2 m²; water permeance 1×10⁻¹¹ m/(Pa·s); osmotic coefficient 80,000 Pa·m³/kg; mass-transfer coefficient 5×10⁻⁵ m/s; initial loop volume 100 L and concentration 1 kg/m³. Feed and discharge are zero. An internal recirculation input of 5×10⁻⁵ m³/s is specified, but **does not affect the membrane closure** because no relationship between recirculation and mass-transfer coefficient has been implemented. All numbers are hypothetical, not specifications or estimated ranges.

Each of the seven inputs is varied separately by −30% and +30% while all others stay fixed. This produces 14 variants plus a baseline, using SciPy `solve_ivp` with RK45, relative tolerance 1×10⁻⁹ and absolute tolerance 1×10⁻¹². These changes are sensitivity probes, not a probability distribution, confidence bounds or realistic independent parameter uncertainties. One-at-a-time variation does not capture interactions or rank parameters globally.

**Boundary caveat:** as permeate leaves, volume falls while pressure remains fixed. This assumes an unspecified compliant or moving storage boundary. The actual NAWI skid's compliance and control are not established. A rigid full loop with no feed or discharge cannot sustain this illustrative scenario as stated. Results therefore should not be attributed to a documented filtration cycle.

## Results

The baseline yields 31.86 L of hypothetical permeate, final loop volume 68.14 L, and final concentration 1.467 kg/m³. The following table shows cumulative permeate volume for individual changes; entries must be read relative to this particular baseline, not as an uncertainty range.

| Input varied | −30% input: cumulative permeate (L) | +30% input: cumulative permeate (L) |
|---|---:|---:|
| Pressure difference | 21.54 | 42.07 |
| Membrane area | 22.47 | 41.04 |
| Water permeance | 22.61 | 40.75 |
| Osmotic coefficient | 33.06 | 30.69 |
| Mass-transfer coefficient | 31.55 | 32.01 |
| Initial loop volume | 31.43 | 32.05 |
| Initial salt concentration | 33.06 | 30.69 |

The pressure, area and permeance probes have a larger effect in this particular scenario than the mass-transfer and initial-volume probes. This is not a general ranking: it depends on the selected conditions, output, duration and perturbation size. Higher hypothetical pressure increases simulated permeate; a larger osmotic coefficient or initial concentration lowers it. At this model point, equal fractional changes to initial concentration and osmotic coefficient produce the same permeate trajectory: the closure depends on their product, and zero feed/discharge with perfect rejection preserves the scaling. Their absolute concentration outputs differ. This is a model symmetry, not evidence that either quantity is unimportant in the real system.

The area/permeance results are similar, but similarity alone is not proof of non-identifiability. The earlier exact area–permeance–mass-transfer scaling symmetry in [2] establishes that these parameters cannot all be uniquely recovered from the specified model outputs without independent information. Additional pressure/flow observations do not resolve that exact symmetry by themselves. This study does not estimate practical identifiability from real measurements.

## Numerical checks and reproducibility

Across the 15 scenarios, maximum absolute water-balance residual is 4.86×10⁻¹⁷ m³ and maximum salt-balance residual is zero to displayed numerical precision. These are internal bookkeeping checks of the implemented equations, not experimental evidence that the assumed balance applies. A baseline rerun at tighter tolerances (`rtol=1×10⁻¹¹`, `atol=1×10⁻¹⁴`) changes cumulative permeate by approximately 5×10⁻¹⁴ L. This single tolerance comparison is not a comprehensive numerical convergence study.

Reproduce from the repository root with `python CCRO_SIMULATOR/uncertainty_sensitivity.py`. Source: [uncertainty_sensitivity.py](../CCRO_SIMULATOR/uncertainty_sensitivity.py); full [scenario table](../CCRO_SIMULATOR/outputs/illustrative_parameter_sensitivity.csv), [assumptions and environment](../CCRO_SIMULATOR/outputs/illustrative_parameter_sensitivity.json), and [figure](../CCRO_SIMULATOR/outputs/illustrative_parameter_sensitivity.png). Figure shows time histories for pressure, permeance, osmotic coefficient and initial volume; the table contains all inputs. Software versions are recorded in the JSON. No dataset files were read, and no cohort was evaluated.

## Implications and next evidence

The study makes the modelling stakes concrete: pressure difference and membrane properties must be measured or independently constrained, and loop volume/compliance and salt calibration must be documented to make the simulated state physically interpretable. The exact dataset-specific barriers and priority measurements are detailed in [3]. A defensible next experimental study requires run-specific pressure taps and calibration, membrane identification and clean-water tests, in-range feed/permeate flow, loop inventory and drain routing, and conductivity-to-concentration calibration. Independent or prospective evaluation remains necessary after a model and its parameter-estimation procedure are frozen.

## References

[1] “CCRO governing equations,” project research record, [CCRO_GOVERNING_EQUATIONS.md](CCRO_GOVERNING_EQUATIONS.md), including source-specific references and assumptions.

[2] “Coupled CCRO model report,” project research record, [CCRO_COUPLED_MODEL_REPORT.md](CCRO_COUPLED_MODEL_REPORT.md); “Membrane parameter assessment,” [CCRO_MEMBRANE_PARAMETER_ASSESSMENT.md](CCRO_MEMBRANE_PARAMETER_ASSESSMENT.md).

[3] “Dataset 4 instrument evidence and implications for RO modelling,” project research record, [NAWI_DATASET4_INSTRUMENT_EVIDENCE.md](NAWI_DATASET4_INSTRUMENT_EVIDENCE.md).
