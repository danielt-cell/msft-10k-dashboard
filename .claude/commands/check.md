---
description: Run tests and lint, then confirm the FY26 headline KPIs still match the 10-K
---
1. Run `.venv/bin/python -m pytest tests -q` and `.venv/bin/ruff check .`.
2. Load the data with `metrics.load()` and print FY26 revenue, operating income, operating margin, diluted EPS, Microsoft Cloud and capex.
3. Compare with the 10-K values in CLAUDE.md and report any difference. Fix failures only by correcting code or data that is provably wrong, and say what you changed.
