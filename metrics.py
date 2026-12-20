"""Loads the 10-K data (CSV, $mm) and computes the deck's Section 2 metrics.

Everything here mirrors the 10K_Deck_Spec.md calculation dictionary, so the dashboard and the
PowerPoint deck show the same numbers.
"""

from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"

# FY16 opening balances (FY18 10-K restated equity; FY16 10-K) – used for FY17 averages and ΔNWC
FY16 = dict(equity=83090, cash_sti=113240, debt=53687, ar=18277, inv=2251, ap=6898, accr=5264)


def load():
    inc = pd.read_csv(DATA / "income_statement.csv")
    cf = pd.read_csv(DATA / "cash_flow.csv")
    bs = pd.read_csv(DATA / "balance_sheet.csv")
    seg = pd.read_csv(DATA / "segments.csv")
    prod = pd.read_csv(DATA / "revenue_by_product.csv")
    df = inc.merge(cf, on="fiscal_year").merge(bs, on="fiscal_year").sort_values("fiscal_year").reset_index(drop=True)
    df["fy"] = "FY" + (df.fiscal_year % 100).astype(str).str.zfill(2)
    return add_metrics(df), seg, prod


def _avg(s, first_prev):
    prev = s.shift(1)
    prev.iloc[0] = first_prev
    return (s + prev) / 2


def add_metrics(d):
    d = d.copy()
    r = d.revenue
    d["revenue_growth"] = r.pct_change()
    d["gross_margin"] = d.gross_profit / r
    d["opex"] = d.research_development + d.sales_marketing + d.general_admin + d.impairment_restructuring
    d["opex_pct"] = d.opex / r
    d["operating_margin"] = d.operating_income / r
    d["net_margin"] = d.net_income / r
    d["etr"] = d.income_tax / d.pretax_income
    d["eps_growth"] = d.diluted_eps.pct_change()
    d["cloud_share"] = d.microsoft_cloud / r
    d["other_services"] = d.service_revenue - d.microsoft_cloud
    d["incremental_margin"] = d.operating_income.diff() / r.diff()
    # cash flow
    d["ebitda"] = d.operating_income + d.dna
    d["adj_ebitda"] = d.ebitda + d.sbc + d.one_off_charges
    d["nopat"] = d.operating_income * (1 - d.tax_rate_normalized)
    d["ap_operating"] = d.accounts_payable - d.capex_payables
    d["nwc"] = d.accounts_receivable + d.inventories - d.ap_operating - d.accrued_compensation
    nwc16 = FY16["ar"] + FY16["inv"] - FY16["ap"] - FY16["accr"]
    d["delta_nwc"] = d.nwc.diff()
    d.loc[0, "delta_nwc"] = d.nwc.iloc[0] - nwc16
    d["fcf"] = d.nopat + d.dna - d.capex - d.delta_nwc
    d["fcf_margin"] = d.fcf / r
    d["fcf_conversion"] = d.fcf / d.nopat
    d["cfo_minus_capex"] = d.cfo - d.capex
    d["capex_pct"] = d.capex / r
    d["shareholder_return"] = d.buybacks_program + d.dividends_paid
    # balance sheet
    d["liquidity"] = d.cash + d.short_term_investments
    d["gross_debt"] = d.short_term_debt + d.long_term_debt
    d["net_debt"] = d.gross_debt - d.liquidity
    d["leases"] = d.operating_lease_liabilities + d.finance_lease_liabilities
    d["net_debt_incl_leases"] = d.net_debt + d.leases
    d["net_debt_to_ebitda"] = d.net_debt / d.adj_ebitda
    d["current_ratio"] = d.total_current_assets / d.total_current_liabilities
    d["debt_to_equity"] = d.gross_debt / d.equity
    d["roe"] = d.net_income / _avg(d.equity, FY16["equity"])
    d["invested_capital"] = d.gross_debt + d.equity - d.liquidity
    d["roic"] = d.nopat / _avg(d.invested_capital, FY16["debt"] + FY16["equity"] - FY16["cash_sti"])
    d["dso"] = d.accounts_receivable / r * 365
    d["unearned_total"] = d.unearned_revenue_st + d.unearned_revenue_lt
    return d


def cagr(first, last, years=9):
    if first is None or last is None or first <= 0 or last <= 0:
        return None
    return (last / first) ** (1 / years) - 1
