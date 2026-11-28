"""Export reproducible validation results and the Part I summary figure.

Run from any directory: python scripts/generate_validation_report.py
"""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from app.math.experiments import validation_summary  # noqa: E402


def main() -> None:
    data = validation_summary()
    output = ROOT / 'research_results'
    output.mkdir(exist_ok=True)
    (output / 'validation_summary.json').write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for filename, key in [('thresholds.csv', 'thresholds'), ('stable_regimes.csv', 'regimes')]:
        rows = data[key]
        with (output / filename).open('w', newline='', encoding='utf-8') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    if not data['all_regimes_match']:
        raise RuntimeError('One or more period-detection checks failed')
    print('Validated: 5 / 5 attracting regimes; thresholds and residuals exported')
    print(f'Output: {output}')


if __name__ == '__main__':
    main()
