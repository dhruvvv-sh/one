"""One-at-a-time hypothetical CCRO sensitivity; no plant data or fitting.

Run: python CCRO_SIMULATOR/uncertainty_sensitivity.py
All inputs are illustrative, not calibrated uncertainty intervals. The model
assumes imposed membrane pressure with an unspecified compliant storage boundary.
"""
from pathlib import Path
import csv
import json
import platform

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import scipy

from ccro_simulator import InitialState, Interval, simulate
from ccro_simulator.membrane import PerfectRejectionFilmParameters
from ccro_simulator.operation import Mode

OUT = Path(__file__).resolve().parent / 'outputs'
OUT.mkdir(exist_ok=True)
BASE = {
    'area_m2': 2.0,
    'water_permeance_m_per_pa_s': 1e-11,
    'osmotic_coefficient_pa_m3_per_kg': 8e4,
    'mass_transfer_coefficient_m_s': 5e-5,
    'initial_volume_m3': 0.1,
    'initial_concentration_kg_m3': 1.0,
    'pressure_difference_pa': 1e6,
}
DURATION_S = 1800.0
FACTORS = (0.7, 1.3)
MEMBRANE_KEYS = tuple(list(BASE)[:4])


def run(values, *, rtol=1e-9, atol=1e-12):
    membrane = PerfectRejectionFilmParameters(**{k: values[k] for k in MEMBRANE_KEYS})
    interval = Interval(duration_s=DURATION_S, mode=Mode.FILTRATION,
        feed_flow_m3_s=0.0, feed_concentration_kg_m3=0.0,
        discharge_flow_m3_s=0.0, recirculation_flow_m3_s=5e-5,
        discharge_concentration_kg_m3=None, well_mixed_discharge=True,
        membrane=membrane, membrane_pressure_difference_pa=values['pressure_difference_pa'])
    return simulate(InitialState(values['initial_volume_m3'], values['initial_concentration_kg_m3']),
                    [interval], rtol=rtol, atol=atol)


def summary(r):
    return {'initial_permeate_l_min': float(r['permeate_flow_m3_s'][0]*60000),
            'final_permeate_l_min': float(r['permeate_flow_m3_s'][-1]*60000),
            'cumulative_permeate_l': float(r['cumulative_permeate_m3'][-1]*1000),
            'final_volume_l': float(r['volume_m3'][-1]*1000),
            'final_concentration_kg_m3': float(r['concentration_kg_m3'][-1]),
            'max_abs_water_residual_m3': float(np.max(np.abs(r['water_balance_residual_m3']))),
            'max_abs_salt_residual_kg': float(np.max(np.abs(r['salt_balance_residual_kg'])))}


def main():
    baseline_result = run(BASE)
    baseline = summary(baseline_result)
    rows = [{'varied_input': 'baseline', 'factor': 1.0, 'input_value': None, **baseline}]
    traces = {}
    for name in BASE:
        for factor in FACTORS:
            values = dict(BASE)
            values[name] *= factor
            result = run(values)
            rows.append({'varied_input': name, 'factor': factor, 'input_value': values[name], **summary(result)})
            traces[(name, factor)] = result
    with (OUT / 'illustrative_parameter_sensitivity.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), constrained_layout=True)
    for ax, name in zip(axes.flat, ['pressure_difference_pa', 'water_permeance_m_per_pa_s',
                                     'osmotic_coefficient_pa_m3_per_kg', 'initial_volume_m3']):
        for factor, label in [(0.7, '−30%'), (1.0, 'baseline'), (1.3, '+30%')]:
            r = baseline_result if factor == 1.0 else traces[(name, factor)]
            ax.plot(r['time_s']/60, r['permeate_flow_m3_s']*60000, label=label)
        ax.set_title(name.replace('_', ' '), fontsize=9)
        ax.set_xlabel('Time (min)')
        ax.set_ylabel('Permeate flow (L/min)')
        ax.grid(alpha=.25)
    axes[0, 0].legend(fontsize=8)
    fig.suptitle('Hypothetical sensitivity: not pilot predictions', fontsize=12)
    fig.savefig(OUT / 'illustrative_parameter_sensitivity.png', dpi=180)
    plt.close(fig)
    tighter = summary(run(BASE, rtol=1e-11, atol=1e-14))
    info = {'classification': 'hypothetical one-at-a-time sensitivity; not uncertainty bounds, fit or validation',
            'baseline_inputs': BASE, 'duration_s': DURATION_S, 'factors': FACTORS,
            'assumptions': ['perfect rejection and quasi-steady concentration polarization',
                'well-mixed liquid with no feed or discharge; constant imposed pressure',
                'changing volume with imposed pressure assumes unspecified compliant storage',
                'recirculation is not coupled to mass transfer in this closure'],
            'baseline_outputs': baseline, 'tighter_tolerance_outputs': tighter,
            'solver': {'method': 'scipy solve_ivp default RK45', 'rtol': 1e-9, 'atol': 1e-12},
            'software': {'python': platform.python_version(), 'numpy': np.__version__, 'scipy': scipy.__version__, 'matplotlib': matplotlib.__version__},
            'max_water_residual_m3_across_scenarios': max(row['max_abs_water_residual_m3'] for row in rows),
            'max_salt_residual_kg_across_scenarios': max(row['max_abs_salt_residual_kg'] for row in rows)}
    (OUT / 'illustrative_parameter_sensitivity.json').write_text(json.dumps(info, indent=2)+'\n')
    print(json.dumps(info, indent=2))


if __name__ == '__main__':
    main()
