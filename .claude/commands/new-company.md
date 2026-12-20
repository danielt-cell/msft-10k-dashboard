---
description: Rebuild the dashboard for another company from its 10-Ks
argument-hint: <TICKER> <fiscal year>
---
Rebuild this dashboard for $ARGUMENTS.

1. Ask me for the 10-K PDFs (or the ticker, to use SEC EDGAR XBRL company facts) covering 10 fiscal years: P&L/cash flow from the 10-Ks for FY T, T-3, T-6, T-9; balance sheet from FY T, T-2, T-4, T-6, T-8.
2. Extract every column of the five CSVs in `data/` in $mm, using the latest restated value for each year. Flag segment or definition changes and keep old-basis rows where a bridge is needed.
3. Replace the CSVs (same columns), update the opening balances in `metrics.py`, the title and any company-specific captions in `app.py` (e.g. "Microsoft Cloud" → the company's key metric), and the expected KPIs in `tests/` and CLAUDE.md.
4. Run `/check`, then start the app and tell me what each tab shows and any data caveats.
