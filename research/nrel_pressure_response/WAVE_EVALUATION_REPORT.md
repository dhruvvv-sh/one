# Frozen wave-profile transfer evaluation

The [protocol](WAVE_EVALUATION_PROTOCOL.md) was saved and hashed before model scoring. The script verifies that hash before loading source files; the archive hash, sklearn version and cohort sizes are in `wave_metadata.json`. This is same-skid transfer to two WEC-Sim-derived experimental pressure profiles, not independent plant validation. The files were inventoried and quality-screened previously, and their experimental chronology relative to training is unknown. Training, features, horizons and fixed model settings are specified in the protocol. The evaluation cohort has now been consumed.

| Wave profile | Horizon | N | Persistence | Boosting: current | Boosting: pressure history | Boosting: flow history |
|---|---:|---:|---:|---:|---:|---:|
| Sea state 6 | 10 s | 867 | 0.4031 | 0.3856 | 0.5020 | 0.4016 |
| Sea state 4 | 10 s | 947 | 0.4125 | 0.4157 | 0.4403 | 0.4103 |
| Sea state 6 | 60 s | 857 | 0.4905 | 0.5738 | 0.7337 | 0.5808 |
| Sea state 4 | 60 s | 937 | 0.6465 | 0.9778 | 1.4038 | 1.1346 |

Values are MAE (L/min), calculated over the same eligible origins within each horizon/file; RMSE and exact scores are in `wave_metrics.csv`. Pressure history increased MAE compared with current-only boosting for both wave profiles and both horizons. Persistence had lower MAE than all boosted models on both files at 60 s. At 10 s current-only boosting had lower MAE on sea state 6 and flow-history boosting was marginally lowest on sea state 4; small differences are descriptive, not evidence of significance. Forecast windows overlap, there are only two dependent experimental profiles, and amplitude extends below the ramp-training pressure range. These observations do not identify the reason for the performance gap or establish performance at another plant.

The result does not reproduce the ramp-specific pressure-history improvement on these waveforms. It does not prove history is generally harmful; transfer, input distribution, model settings, experimental carryover and sensor timing were not isolated. Per-origin `wave_predictions.csv.gz` records prediction/target source row indices (0-based excluding header). The source archive is unchanged. Reproduce with `/opt/miniconda3/bin/python3 research/nrel_pressure_response/wave_evaluation.py /path/to/649.zip`.
