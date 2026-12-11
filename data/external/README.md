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

## TU Delft fluctuating-operation RO data

Place the original `data.zip` in `tu_delft/`. The user-provided [4TU dataset
page](https://data.4tu.nl/datasets/d42d834b-e84b-41ce-976c-d5cc5c9ccb63)
was inaccessible during review, so archive identity and dataset reuse terms
remain to be independently verified. The associated [thesis record](https://repository.tudelft.nl/record/uuid%3Aefdb76ac-3021-4136-9587-c5230a390c99)
describes a small RO experiment with artificial seawater and wind-driven pump
fluctuations. The thesis record lists restrictions on redistribution of its
text; do not assume those terms describe the data archive's license.

The archive includes DASYLab `.ASC` recordings, MATLAB plotting scripts and
other files. A sampled recording has time, conductivity, pressure, flow and
voltage columns. The plotting script labels the voltage channels as pump speed
signals; do not treat them as electrical power without further evidence. Check
channel definitions, units, recording validity and test conditions for each run.
