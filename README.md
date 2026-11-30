# Service request SLA analysis

How much does a resolved-only SLA report hide overdue open work?

The ticket generator uses seed 46. It creates fictional requests with urgent and standard targets of 24 and 48 elapsed hours. These are scenario rules, not a company policy. The observation cutoff is 31 March 2026 at 23:59:59.

A request enters the SLA denominator only when its deadline has passed by the cutoff. An unresolved overdue request is a breach. A request resolved exactly at its deadline is on time. Resolutions after the cutoff are treated as unresolved at that snapshot. The separate resolved-only rate is shown to demonstrate its selection bias.

## Run

The core pipeline needs Python 3.10 or later and no extra packages.

```sh
python analysis.py
python -m unittest -v
```

The CSV fixtures are included. `generate_data.py` recreates them with the same seed. `analysis.py` writes a SQLite database, JSON results, a quarantine log and a filterable browser report under `outputs/`.

For the independent pandas check and chart:

```sh
python -m pip install -r requirements.txt
python explore.py
python -m http.server 8000
```

Open `http://localhost:8000/outputs/dashboard.html`. The chart is included, so the report can also be opened directly. The filter changes visible table rows. No data leaves the browser.

## Files to inspect

- `metrics.sql`: denominator, cutoff and aggregation rules.
- `analysis.py`: validation, database loading and report export.
- `explore.py`: pandas cross-check and matplotlib chart.
- `test_analysis.py`: small examples for the important boundary cases.
- `data/DICTIONARY.md`: fields and definitions.
- `reports/findings.md`: results and interpretation limits.
