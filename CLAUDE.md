# MSFT 10-K Deep-Dive dashboard

Streamlit dashboard of Microsoft's 10-K data, FY17–FY26 (fiscal year ends June 30). It is the interactive version of the "10-K Company Deep-Dive" PowerPoint deck and uses the same numbers and formulas.

## Commands
- Setup (once): `bash scripts/setup.sh` (Mac/Linux) or `powershell -File scripts/setup.ps1` (Windows) → creates `.venv`
- Run: `.venv/bin/streamlit run app.py` (Windows: `.venv\Scripts\streamlit.exe run app.py`) → http://localhost:8501
- Tests: `.venv/bin/python -m pytest tests -q` – must pass before any commit
- Lint/format: `.venv/bin/ruff check . && .venv/bin/ruff format .`

## Layout
- `app.py` – the page: sidebar year filter, headline sentence, 6 KPIs, tabs Revenue / Profitability / Cash flow & capital / Balance sheet / Data
- `metrics.py` – `load()` reads `data/*.csv` and `add_metrics()` computes every derived metric
- `data/*.csv` – raw 10-K figures in **$mm**, one row per fiscal year (`segments.csv` and `revenue_by_product.csv` are long format)
- `tests/` – `test_data.py` (tie-outs: P&L, balance sheet balances, segments sum, FCF bridge), `test_app.py` (app runs)

## Rules
- Data files hold only reported 10-K values in $mm. Anything computed (margins, FCF, ROIC, NWC…) lives in `metrics.py`, never in the CSVs.
- Formulas follow the deck spec's calculation dictionary: CAGR = (last/first)^(1/9) − 1 over FY T-9 → FY T; FCF = EBIT × (1 − t) + D&A − capex − ΔNWC; NWC = AR + inventory − operating AP − accrued comp (AP excludes capex payables); ROIC = NOPAT / avg(debt + equity − cash & ST investments).
- Use the latest restated value for each year. Segments: FY17–FY23 as previously reported, FY24–FY26 recast (FY25 realignment); keep the FY24 old-basis rows for like-for-like growth.
- Chart palette, in order: navy #1F3864, blue #4472C4, grey #BFBFBF, grey-blue #7488A5, green #82A47C. Percent metrics as lines, $ as columns, charts in $bn.
- Show own calculations as "own analysis"; never present EBITDA, FCF or ROIC as reported by Microsoft.
- After changing data or formulas, run the tests and check the headline KPIs still match the 10-K (FY26: revenue $331,839mm, operating income $155,237mm, diluted EPS $17.95).

## Swapping in another company
Replace the five CSVs in `data/` keeping the same columns, update `FY16` opening balances in `metrics.py` (balances one year before the first year), the title in `app.py`, and the expected KPIs in `tests/`. Use `/new-company` for the guided flow.
