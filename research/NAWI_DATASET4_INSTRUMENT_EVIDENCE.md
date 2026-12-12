# Dataset 4 instrument evidence and implications for RO modelling

12 December 2026. This record reconciles the local global instrument workbook, its manuals, a manufacturer data sheet, the published CCRO schematic, and the previously screened Dataset 4 candidate. It does not establish that the published system or every workbook entry describes the exact configuration on the date of this experiment. No model was calibrated or validated, and the consumed Dataset 2 joint-pump cohort was not reopened.

## Scope and provenance

The candidate is the **retrospectively selected** longest `permeate_proxy_candidate` segment in Dataset 4, Step Change 2, `Dataset10.csv`, data rows 1096–14011 inclusive, nominally 26 August 2021, 00:05:24–01:38:50; time zone is not documented. The segment contains 12,916 observations over 5,605.75 s and has `STATE=Experiment`. This label does not prove a particular hydraulic phase. The archive member SHA-256, selection, ranges and reproducible script are in [candidate details](nawi_physical_screen/dataset4_longest_signal_candidate.json) and [inspection script](nawi_physical_screen/inspect_candidate.py). Selection and screening are exploratory; the segment is not an untouched holdout.

The local metadata source is [1], `Global_MetaData.zip`, workbook `Global_MetaData/Actuator_Sensor_Metadata/Actuator_Sensor_Metadata.xlsx`, worksheet `ActuatorsAndSensors`. A concise machine-readable version of the evidence is [dataset4_instrument_evidence.json](nawi_physical_screen/dataset4_instrument_evidence.json). Installation dates and `N/A` removal entries support temporal plausibility only; they do not verify serial number, actual wiring or the state of the workbook on the experimental date. The workbook lists validation frequencies, not calibration results or certificates.

## Findings

| Item | Evidence | Interpretation for this run |
|---|---|---|
| Feed flow | Workbook row 5 lists a stainless ½-inch G2 turbine meter, influent, range 3.78–37.8 L/min, installation “Winter 2021”; removal `N/A` [1]. Manufacturer G2 data sheet lists 3.8–38 L/min for the ½-inch non-PVDF model [2]. | Recorded 1.077–2.359 L/min throughout the selected segment is below the workbook range. Consistent family documentation strengthens the range warning, but neither source proves which individual meter or scaling was in use. Do not infer measured accuracy below range. |
| Permeate flow | Row 6 names JLC 800 model 824, 0.5–15 L/min [1]. | Candidate readings 1.174–2.511 L/min are within that stated range; this is necessary but not sufficient evidence of accuracy or correct mapping. Individual calibration and installation for the run remain unverified. |
| Feed conductivity | Row 2 describes a Sensorex TCSMA transmitter at “Influent or Discharge” and records removal “Spring 2021” [1]. | Feed conductivity remains populated in the August candidate. The listed device cannot be confidently assigned to that channel for this run; an undocumented replacement, remapping or other acquisition path may exist. The record does not prove the readings are invalid or calculated. |
| Recycle conductivity | Row 4 lists AST41 installed 1 May 2021; the published related study identifies AST60 [1], [3]. | Exact installed sensor, transfer calibration and relation to local channel require confirmation. Conductivity is not directly salt mass concentration. |
| Pressure | Row 12 describes an influent Ashcroft K1; [3] locates a K1 at feed-pump outlet. Candidate reject-pressure entries are all zero; no corresponding reject-pressure instrument was identified in the workbook. | Exact locations, referencing, calibration and downstream/permeate pressures are unverified. A zero-valued channel is not a verified zero-pressure measurement. Feed-pump discharge alone does not establish membrane transmembrane pressure. |
| Feed pump | Rows 8–9 record D10 removal and D03 installation on 27 May 2021. The published system instead names an M03E [1], [3]. | This is evidence of a **pump**, not flow-meter, change. The nominal date is consistent with the D03 entry but does not establish run configuration or resolve the published model designation. |

The related paper describes a pilot with a 7.9 m² BW30-4040 element, VFD-driven pumps, two specified turbine meters, and a simplified schematic [3]. It does not document the individual Dataset 4 meter identity, feed-meter calibration or this run's exact membrane; its published hardware parameters should not be transferred to the candidate as verified facts. The schematic defines conceptual CC and plug-flow routing for the paper's operating system, but it is not a dataset-specific P&ID or proof of the candidate's phase.

## Consequences for physical modelling

1. **Permeate-signal exploration:** The in-range signal can support a descriptive time-series investigation conditional on sensor identity and calibration. Pressure and conductivity relationships remain exploratory associations; no causal inference or absolute prediction accuracy follows.
2. **Water balance:** Feed flow is below the documented meter range, physical boundary and discharge are unverified, and loop inventory is not independently observed. Assuming feed equals permeate under a rigid, closed-discharge loop is a conditional conservation constraint, not an independent test of that balance.
3. **Salt balance and membrane transport:** A conductivity-to-concentration calibration, actual solution composition and temperature treatment, loop volume, pressure boundary and membrane area/transport properties are not established. These data do not identify area and permeance separately; in the implemented film model, additional parameter symmetry persists. Do not force a calibration or claim predictive validation.
4. **Pump energy:** Recorded pump-power channels remain provisional; published mention of current transducers does not establish each archived channel's conversion, electrical measurement boundary or uncertainty.

## Evidence needed next

- Run-specific dated instrument list, serial numbers, replacement history and channel mapping, including identification of the August feed-conductivity source.
- Feed-meter low-flow calibration or an independently calibrated low-flow reference, plus permeate meter calibration and acquisition latency/synchronization.
- P&ID and measured valve state, explicit drain flow or verified closed-drain conditions, initial loop volume and any compliance/storage measurement.
- Feed and concentrate composition, conductivity–concentration calibration at relevant temperature and pressure, membrane model, area and clean-water/permeance and rejection measurements.
- Pressure taps and calibrated pressures at membrane feed, reject and permeate; documentation sufficient to calculate the appropriate pressure driving force and axial drop.
- New, suitably instrumented experiments or a prospectively reserved independent dataset to assess predictive performance. Existing screened records are exploratory and the joint-pump cohort is already consumed.

Until this evidence is available, the supported immediate work is a **conditional sensitivity or synthetic-verification study**, with assumptions and non-identifiability shown explicitly; it is not a defensible fitted, physically validated digital twin. The simulator already contains illustrative and identifiability demonstrations. Additional simulations should answer a specified question rather than be mistaken for experimental validation.

## References

[1] K. Villez *et al.*, “NAWI Seedling Project: Foundational Control Methods for Water Treatment Systems—Online Actuator and Sensor Data,” Oak Ridge National Laboratory, dataset, [doi:10.7481/1963162](https://doi.org/10.7481/1963162), `Global_MetaData.zip` and Dataset 4.

[2] Great Plains Industries, “FLOMEC G2 Series Turbine Meters,” data sheet IND-1043-G2, rev. A, Aug. 2021. [Online]. Available: https://www.aquip.com.au/wp-content/uploads/2021/09/FLOMEC%C2%AE-G2-Series-Turbine-Meters-Data-Sheet.pdf. The data sheet is a product-family specification, not the certificate of the installed instrument.

[3] D. Chowdhury *et al.*, “Autonomous online optimization of a closed-circuit reverse osmosis system,” *Water Research X*, vol. 26, Art. no. 100279, 2025, [doi:10.1016/j.wroa.2024.100279](https://doi.org/10.1016/j.wroa.2024.100279).
