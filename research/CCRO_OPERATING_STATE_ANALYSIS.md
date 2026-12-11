# CCRO operating-state characterization

11 December 2026. Scope: the NAWI CCRO skid, independent of the Gijang desalination configuration. Sources: Dataset 2 README and sensor metadata [1]; related pilot study [2]; existing Dataset 2 single-pump development/validation analysis [3]. This document distinguishes device commands/labels from confirmed physical behavior. Equipment and controller-version equivalence across studies and files is not established.

| State or event | Documented evidence | What Dataset 2 supports | Remaining uncertainty |
|---|---|---|---|
| Closed-circuit filtration | [2, §2] describes feed into a loop, concentrate recirculation, permeate production, and switch at an upper reject-conductivity threshold. Dataset 2 README describes filtration then drainage [1]. | `Brine Discharge Valve Position=RECIRCULATE` is a documented logged valve-position label consistent with a filtration proxy. | The label could be commanded or logical rather than measured valve feedback. Initialization or stabilization may occur under the same valve label. A high-pressure loop is not proven solely by this label. |
| Drainage / plug-flow flushing | [2] describes valve diversion to drain and a change in recirculation operation. Dataset 2 README gives upper/lower conductivity thresholds and drainage sequencing specific to those runs [1]. | `DISCHARGE` indicates a logged valve-position label compatible with drainage. | Actual valve travel, pump ramp, threshold delays, out-of-range permeate measurements and equipment-level flow paths need confirmation; do not import different threshold values from [2]. |
| Stable valve configuration | Analysis definition: a known label remains unchanged for all logged samples in an interval. | Reproducible operational *proxy* using within-file values, including all intermediate samples. | Stable valve label does not establish steady hydraulic, thermal, chemical or controller state; dynamic sinusoidal excitation continues. |
| Valve transition | Analysis definition: one or more changes among known logged labels between origin and horizon endpoint. | Proxy for a logged switching event; timestamps limited by acquisition. | Actuator command/physical travel delay, sensor latency and transient completion are unknown. Unknown labels must remain unknown. |
| Startup / stabilization | Related controller code and other datasets include `STATE` strings; Dataset 2 single-pump files used here do not provide the same full state enumeration. | Can describe observed valve and pump commands; cannot unambiguously separate startup/stabilization from filtration in Dataset 2. | Original LabVIEW VI state logic and hardware I/O logs are required. Do not transfer Dataset 3 numeric codes into Dataset 2. |

Paper [2] describes two VFDs, conductivity-based phase switching, flow control, permeate and reject turbine meters and current transducers. Dataset 2's README says PI control brings setpoints to a nominal condition before the controller is turned off and sinusoidal pump excitation is applied, followed by drainage. Dataset-specific values take precedence for those experiments. The 13 single-pump training and six validation files were previously checked for exact full-row and wall-clock interval overlap; no overlap does not establish controller-state independence. The malformed no-perturbation file and two other exclusions remain excluded.

Sensor manuals [1] identify an influent pressure sensor, flow and conductivity devices and the 0.5 L/min lower specification for the JLC 824 permeate meter; they do not provide event annotation, physical valve travel or a validated operating-state classifier. A label-based segmentation is adequate for exploratory stratification with unknown/unclassified retained; it is not a verified state observer or proof of hydraulic steady state. Obtain original VI version 7.10, pump VFD configuration, valve command and position feedback, phase event timestamps and detailed routing to establish reliable states. The phase analyses in [3] do not demonstrate statistical independence.

## References

[1] K. Villez *et al.*, “NAWI Seedling Project: Foundational Control Methods for Water Treatment Systems—Online Actuator and Sensor Data,” ORNL, dataset and Dataset 2 README/global metadata, [doi:10.7481/1963162](https://doi.org/10.7481/1963162).

[2] D. Chowdhury *et al.*, “Autonomous online optimization of a closed-circuit reverse osmosis system,” *Water Research X*, vol. 26, Art. 100279, 2025, [doi:10.1016/j.wroa.2024.100279](https://doi.org/10.1016/j.wroa.2024.100279).

[3] [Horizon and regime analysis](FORECAST_HORIZON_OPERATING_REGIME_ANALYSIS.md), current research project, 2026.

## Frozen joint-regime observation

After freezing the evaluation protocol, Dataset 2 joint-pump files were evaluated once. Window-wide logged valve changes were associated with larger pump-channel errors than stable labels; this does not validate the labels as physical actuator states or independent transitions. See [joint-pump evaluation](CCRO_JOINT_PUMP_EVALUATION_REPORT.md).
