# From Stability to Chaos — Part I

**Scope:** logistic map, fixed points, local stability, period doubling, period-2/4/8/16 cycles, bifurcation/cobweb plots, numerical validation. This repository is Participant 1's module of a three-part research project.

## Quick start (Windows)

Double-click `start.bat` from the project root. The launcher checks the FastAPI health endpoint before starting Vite; `stop.bat` stops both services. Local UI: http://127.0.0.1:5173/ ; OpenAPI docs: http://127.0.0.1:8000/docs.

Manual alternative, from separate terminals:

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

```powershell
cd frontend
npm install
npm run dev
```

## Reproducible checks

```powershell
cd backend
python -m pytest -q
```

From the project root:

```powershell
python scripts/generate_validation_report.py
```

This writes `research_results/{thresholds.csv,stable_regimes.csv,validation_summary.json}`. The `/api/v1/research/validation` endpoint uses the same mathematical module.

For frontend static checks after `npm install`:

```powershell
cd frontend
npm run typecheck
npm run build
```

## Mathematics

- Editable IEEE source: `math/part1.tex`
- Compiled seven-page report: `math/part1.pdf`
- Existing mathematical figures: `math/*.png`
- Final independent validation: `research_results/`
- Theory of invariant interval, fixed points, one-sided/nonhyperbolic stability, exact period-2 multiplier, numerical period-4/8/16 thresholds, transient error and float32-vs-float64 diagnostics.

## Modules

| Python module | Responsibility |
| --- | --- |
| `math/logistic.py` | iteration and trajectories |
| `math/stability.py` | fixed points and stability |
| `math/cycles.py` | multipliers, primitive periods, period doubling |
| `math/bifurcation.py` | vectorized bifurcation data |
| `math/cobweb.py` | indexed animation geometry |
| `math/accuracy.py` | convergence and numerical precision |
| `math/experiments.py` | independent final validation |
| `api/routes.py`, `api/schemas.py` | HTTP interface and request validation |

## Integration with teammates

Read `PART1_HANDOFF.md` for the React import, API routes, CORS configuration and research ownership boundaries. Part I's CSS is scoped under `.part1-lab` to minimize collisions with other React pages.

## Important limits

A finite trajectory or unrecognized period is **not proof of chaos**. Period detection is empirical and can fail near thresholds. The table of higher period-doubling thresholds is a numerical consistency check, not a rigorous computer-assisted proof. The other two participants own Lyapunov analysis, continuous-vs-discrete comparisons, Feigenbaum universality and feedback control.
