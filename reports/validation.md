# Validation

Checked 14 Oct 2026.

`python analysis.py`, `python -m unittest -v` and `python explore.py` ran successfully. Four boundary checks passed: overdue open requests, deadlines beyond the cutoff, resolution exactly at the deadline and invalid dates. The pandas script independently matched eligible, breached, closed and late-closed counts for every channel.

The results apply to the included synthetic fixture and named boundary examples. No company system or real operational performance was tested.

The browser report was checked in Microsoft Edge. Channel filtering changed the visible rows, the chart loaded, and desktop and mobile views had no page-level overflow or JavaScript errors. Screenshots are in `reports/images/`.
