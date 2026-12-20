# Microsoft (MSFT) – 10-K Deep-Dive dashboard, FY17–FY26

Interactive Streamlit version of the 10-K Deep-Dive deck: revenue, segments, margins, cash flow, capital returns and balance sheet over 10 fiscal years (fiscal year ends June 30).

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Push this folder to a GitHub repository (public, or private with Streamlit access).
2. Go to https://share.streamlit.io → **Create app** → pick the repo, branch `main`, main file `app.py`.
3. Click **Deploy**. Every push to `main` redeploys the app.

## Files
| File | What it holds |
|---|---|
| `app.py` | The dashboard (5 tabs: Revenue, Profitability, Cash flow & capital, Balance sheet, Data) |
| `metrics.py` | Loads the CSVs and computes the metrics (same formulas as the deck spec, Section 2) |
| `data/*.csv` | 10-K figures in $mm: income statement, cash flow, balance sheet, segments, FY24–26 revenue by product |

## Sources and caveats
- Microsoft Form 10-K FY18, FY20, FY22, FY24, FY26 (latest restated value for each year); FY16 10-K for opening balances.
- Segments: FY17–FY23 as previously reported; FY24–FY26 recast for the FY25 realignment. `segments.csv` also keeps FY24 on the old basis for like-for-like growth.
- Microsoft Cloud FY17 excludes LinkedIn commercial (definition before FY19).
- EBITDA, Adj. EBITDA, unlevered FCF, NOPAT, ROIC and NWC are own analysis, not reported by Microsoft. FCF uses a tax rate excluding TCJA (FY18) and IP-transfer (FY19, FY22) items, and NWC excludes capex payables.

To reuse for another company, replace the CSVs in `data/` with the same columns.

## Working in VS Code + Claude Code
1. Open the folder in VS Code (`File → Open Folder…`) and accept the recommended extensions (Python, Ruff, Claude Code).
2. Run the setup once: `Terminal → Run Task… → Setup: create .venv and install` (or `bash scripts/setup.sh` / `scripts\setup.ps1`).
3. Select the interpreter `.venv` when VS Code asks (or `Ctrl/Cmd+Shift+P → Python: Select Interpreter`).
4. Press **F5** (“Streamlit: run dashboard”) – the app opens at http://localhost:8501 with the debugger attached.
5. Tests: `Terminal → Run Task… → Run tests`, or the Testing panel.

Claude Code reads `CLAUDE.md` (project rules and commands) and `.claude/settings.json` (pre-approved commands). Custom commands: `/check` (tests + KPI tie-out) and `/new-company <TICKER> <FY>` (rebuild for another company).
