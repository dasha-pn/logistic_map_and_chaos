"""Reproduce Fig. 3 and Fig. 4 of the cumulative IEEE paper.
Run from the repository root: python scripts/generate_accuracy_figures.py
"""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from app.math.accuracy import transient_convergence, precision_divergence

figures = ROOT / 'math' / 'figures'
figures.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(7.3, 4.5))
ns = list(range(0, 2001, 20))
for r in [3.2, 3.44948]:
    # The API limits request rows; chunk this plotting-only experiment.
    results = []
    for start in range(0, len(ns), 25):
        result = transient_convergence(r, 0.2, period=2, transients=ns[start:start+25])
        results.extend(row['max_return_error'] for row in result['measurements'])
    ax.semilogy(ns, [max(y, 1e-16) for y in results], label=f'r={r}', linewidth=1.6)
ax.set_xlabel('Transient iterations N')
ax.set_ylabel('Maximum 2-step return defect')
ax.grid(True, alpha=.25)
ax.legend()
fig.tight_layout()
fig.savefig(figures / 'transient_accuracy.png', dpi=190)
plt.close(fig)

values = precision_divergence(r=4.0, x0=0.2, steps=70, threshold=.01)
fig, ax = plt.subplots(figsize=(7.3, 4.5))
xs=[p['step'] for p in values['samples']]
ys=[max(p['absolute_difference'],1e-17) for p in values['samples']]
ax.semilogy(xs,ys,linewidth=1.5)
ax.axhline(.01,linestyle='--',linewidth=1,label='Threshold = 0.01')
if values['first_threshold_crossing'] is not None:
    ax.axvline(values['first_threshold_crossing'],linestyle=':',linewidth=1,
               label=f'First crossing n={values["first_threshold_crossing"]}')
ax.set_xlabel('Iteration n')
ax.set_ylabel('Absolute difference |float32 - float64|')
ax.grid(True,alpha=.25)
ax.legend()
fig.tight_layout()
fig.savefig(figures / 'precision_accuracy.png', dpi=190)
plt.close(fig)
print('Threshold crossing:',values['first_threshold_crossing'])
