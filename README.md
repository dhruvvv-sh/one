# SWRO Desalination Model

## Plant direction and sensor data

The local external dataset collection and source details are described in
[`data/external/README.md`](data/external/README.md). The large source files are
excluded from Git and need to be restored separately after cloning.

The target process follows intake, screening, filtration, high-pressure RO,
post-treatment and water supply, with concentrate discharge. The existing
modular calculation covers parts of this sequence; intake, post-treatment,
distribution and discharge are not yet detailed process models. The intended
priority is water production subject to water quality and equipment limits,
followed by energy use and suggestions for reducing it at comparable production.
The existing fixed-recovery model cannot determine an optimal operating point.

To inspect a sensor dataset without changing it, run from the project root:

```sh
python3 data/audit_sensor_data.py /path/to/desalination_sensor_data.csv
```

The supplied dataset has no timestamps or product-quality measurements, and its
nonmissing specific-energy values are all 5 kWh/m3. Some complete records do
not satisfy production = feed flow x recovery. Confirm units, provenance and
measurement definitions before calibration. Measured power, product quality,
time-aligned flows and pressures, equipment limits and membrane specifications
are needed to assess actual savings and feasible operating settings. Potential
areas to investigate include energy recovery from RO concentrate, pump
efficiency and pretreatment pressure loss; savings must be measured or modeled
with appropriate equipment data.

## Important: where the printed results come from

This archive contains three distinct things:

1. **Baseline MATLAB calculation** (`baseline/swro_baseline_calculation.m`) computes the reference values directly from a vector of fixed parameters. `validate_SWRO_Baseline.m` runs this function and compares its values to the reference CSV. These results do **not** come from Simulink.
2. **Simulink block model** (`baseline/build_SWRO_Modular_Baseline.m`) is a separate signal-flow implementation.
3. **Membrane-transport example** (`membrane/run_swro_demo.m`) is another standalone calculation with illustrative coefficients. Its plotted and printed results also do **not** come from the Simulink diagram.

The Simulink model is a fixed-condition, steady-state signal model, not a dynamic plant model. In particular, the UF pressure boundary and RO feed pressure are imposed by constants; the UF inlet-pressure signal is terminated, and chemical dosing/control/CIP functions are inactive placeholders. Those assumptions are shown in the diagram and are not plant-control functionality.

These educational models are not validated against plant measurements and are not suitable for plant design, guarantees, or operational control.

## Files

- `RUN_SWRO_PROJECT.m` — one-command entry point.
- `baseline/SWRO_Parameters.m` — fixed baseline inputs and signal names.
- `baseline/swro_baseline_calculation.m` — independent baseline calculation function.
- `baseline/validate_SWRO_Baseline.m` — compares the independent calculation with the reference CSV and saves its outputs.
- `baseline/build_SWRO_Modular_Baseline.m` — constructs the editable Simulink model.
- `baseline/verify_SWRO_Connections.m` — checks that every top-level subsystem input and model output has a signal connection.
- `membrane/run_swro_demo.m` and `membrane/swro_steady_state.m` — independent membrane-transport example.
- `data/SWRO_Baseline_Inputs.csv` and `data/SWRO_Baseline_Reference.csv` — example inputs and benchmark values.

## Requirements and run

MATLAB is required for the `.m` files. Simulink is required to build, audit and run the block diagram. Without Simulink, the standalone calculations can still run; their success is not a Simulink test.

1. Extract the ZIP and set MATLAB's Current Folder to the project root (the folder containing this README and `RUN_SWRO_PROJECT.m`).
2. Run:

```matlab
RUN_SWRO_PROJECT
```

The baseline comparison and membrane example execute independently. If Simulink is available, the runner builds the model when no `.slx` exists, audits its top-level subsystem connections, then simulates it. The runner preserves and reports Simulink errors instead of treating the standalone calculation as a successful model simulation.

To audit an already-built model manually:

```matlab
addpath('baseline')
verify_SWRO_Connections('SWRO_Modular_Baseline')
```

To rebuild manually, from the project root:

```matlab
cd baseline
build_SWRO_Modular_Baseline
```

The builder asks before replacing an existing model. The audit checks top-level wiring only; it cannot certify internal process physics, parameter validity, or correctness of every calculation. Inspect individual subsystem interiors and assumptions for those checks.

## Outputs

- `baseline/SWRO_Baseline_Results.csv` — 27 outputs from the standalone MATLAB reference calculation (not from Simulink).
- `baseline/SWRO_Modular_Baseline.slx` — generated Simulink model, if Simulink is available.
- `membrane/swro_profile.csv` — profile from the standalone membrane example.

Rerunning a step may overwrite its generated output file.

## Modular simulator (first stage)

Run `addpath('modular'); result = run_modular_demo` from the project root.
Edit the component list in `modular/run_modular_demo.m` to choose and order
filters, pumps, UF and RO. `swro_run` passes a stream between components and
returns each outlet, membrane reject streams, power and specific energy.
Stream units are m3/h, bar, degrees C and mg/L; power is kW. An `erd`
component can recover energy from the latest membrane reject using `efficiency`
and `outlet_pressure` fields. The demo reports pump energy before recovery.

This initial engine is a fixed-condition model: filter losses and
membrane recovery and rejection are prescribed, and it does not yet model
arbitrary process graphs, fouling, controls, auxiliaries or live plant data. A `parallel` component accepts cell-array `branches` and flow `fractions` that sum to one; its outlets are mixed at the lowest branch pressure. Filter losses with nonzero water flow are returned as reject streams; captured solids with zero water loss are not tracked separately. Energy recovery is an idealized
power credit; equipment layout and electrical accounting must be checked for
the plant being modeled. Results require calibration and validation before use
for engineering decisions.

Run `test_modular` after adding `modular` to the MATLAB path to check the RO balances and energy accounting.

## Time-based example

Run `addpath('modular'); history = run_dynamic_demo` to simulate 30 days
and plot product flow, power and specific energy. Edit the options in
`modular/run_dynamic_demo.m` for fouling rate and cleaning schedule. The table
records hourly samples and flags cleaning events.

This is an illustrative empirical scenario: fouling reduces fixed RO recovery
and raises pump pressure, while cleaning reduces the fouling index instantly.
It does not implement the paper's dynamic membrane equations, cleaning downtime,
variable feed, or plant calibration. Its parameters are not plant measurements;
use it to explore the software workflow, not to predict plant performance.

## Conceptual 3D view

Run `addpath('modular'); plant_3d_demo` to view the example process and its
calculated outlet flow rates. Rotate the figure using MATLAB's figure tools.
The layout and equipment shapes are illustrative. This first view is not yet
an interactive plant editor; it displays the existing serial demo.

## Interactive plant builder prototype

Run `addpath('modular'); plant_editor`. Choose a component and add it, then
click and drag it. Select a source and press Connect, select a target and press
Connect again. Run opens a 3D view and calculates a single serial chain.
The feed and component parameters are fixed illustrative values in the code;
editing parameters, saving layouts, and arbitrary branching are not yet supported.

## MATLAB calculation API

`swro_api` accepts JSON text with `feed` and `components` fields and returns
JSON text containing `ok` and either `result` or `error`. The feed and component
fields use the same units and definitions as `swro_run`. See
`modular/test_swro_api.m` for an example request. Run `test_swro_api` after
adding `modular` to the MATLAB path. This function is the calculation boundary;
it does not start an HTTP server or provide authentication. Production Server
or a separately deployed backend is needed to expose it to a web application.
