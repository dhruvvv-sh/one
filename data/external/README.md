# External datasets

Original datasets are stored locally in this directory, unmodified. They are
excluded from Git because of their size; a Git clone does not contain them.
Restore them by placing the original files in the folders listed below. Keep
extracted files under `data/external/extracted/`, which is also ignored by Git.
Review the source license and citation terms before redistribution or publication.

## NAWI closed-circuit RO pilot

Source and citation: [NAWI Foundational Control Methods for Water Treatment
Systems](https://doi.org/10.7481/1963162). These are pilot experiments, not a
complete seawater plant. Experiment instructions and limitations are in each
archive's README. Sensor and actuator information is in the metadata archive.

Place these archives in `nawi/`:

- `Dataset1_2021_06_ConventionalOperation.zip` — conventional operation.
- `Dataset2_2021_06_OpenLoopExperiments.zip` — pump perturbations.
- `Dataset3_2021_08_ESC Experiments.zip` — extremum-seeking control.
- `Dataset4_2021_08_OpenLoopExperiments.zip` — system identification and step changes.
- `Dataset5_2021_09_ModelPredictiveControl.zip` — model predictive control.
- `Dataset6_20221_10_BayesianOptimization.zip` — Bayesian optimization.
- `Global_MetaData.zip` — equipment and sensor metadata.

The archive names preserve the source filenames. Source downloads are available
through the linked dataset page. Conditions and control objectives differ between
experiments; review the READMEs before comparing them. Some runs are sequentially
dependent and cannot be assumed independent.

## Kaggle production dataset

Place `desalination_sensor_data.csv` in `kaggle/`. Source: [Seawater
Desalination Plant Sensor Data](https://www.kaggle.com/datasets/drsayed/seawater-desalination-plant-sensor-data/data).
The publisher describes it as real sensor data. Its provenance and measurement
definitions require further verification. Nonmissing specific-energy values are
constant and some records fail a feed-flow/recovery balance; do not use it alone
to validate energy savings.

From the project root, audit this file without changing it:

```sh
python3 data/audit_sensor_data.py data/external/kaggle/desalination_sensor_data.csv
```

These files are research inputs; the existing MATLAB simulations do not yet load
or calibrate themselves from them.
