"""Tie-out checks for the 10-K data (QA checklist of the deck spec). Run: pytest tests -q"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from metrics import load  # noqa: E402

df, seg, prod = load()


def test_ten_fiscal_years():
    assert len(df) == 10 and df.fiscal_year.is_monotonic_increasing


def test_income_statement_ties():
    assert (df.revenue == df.product_revenue + df.service_revenue).all()
    assert (df.gross_profit == df.revenue - df.cost_of_revenue).all()
    opex = df.research_development + df.sales_marketing + df.general_admin + df.impairment_restructuring
    assert (df.operating_income == df.gross_profit - opex).all()
    assert (df.pretax_income == df.operating_income + df.other_income).all()
    assert (df.net_income == df.pretax_income - df.income_tax).all()


def test_eps_matches_net_income_over_shares():
    assert ((df.net_income / df.diluted_shares_mm - df.diluted_eps).abs() < 0.015).all()


def test_balance_sheet_balances():
    assert (df.total_assets == df.total_liabilities + df.equity).all()
    parts = (
        df.total_current_assets
        + df.ppe_net
        + df.operating_lease_rou
        + df.equity_investments
        + df.goodwill
        + df.intangibles
        + df.other_lt_assets
    )
    assert ((df.total_assets - parts).abs() <= 1).all()


def test_segments_sum_to_total():
    s = seg[seg.basis != "FY24 old basis (like-for-like bridge)"].groupby("fiscal_year")[["revenue", "operating_income"]].sum()
    m = df.set_index("fiscal_year")
    assert (s.revenue == m.revenue).all()
    # FY17 had a $306mm corporate impairment & restructuring charge outside the segments
    assert ((s.operating_income - m.impairment_restructuring) == m.operating_income).all()


def test_product_lines_sum_to_total():
    t = prod.groupby("fiscal_year").revenue.sum()
    m = df.set_index("fiscal_year").revenue
    assert all(t[y] == m[y] for y in t.index)


def test_fcf_bridge():
    calc = df.nopat + df.dna - df.capex - df.delta_nwc
    assert ((calc - df.fcf).abs() < 0.01).all()


@pytest.mark.parametrize("col", ["revenue", "operating_income", "net_income", "total_assets"])
def test_no_missing_values(col):
    assert df[col].notna().all()
