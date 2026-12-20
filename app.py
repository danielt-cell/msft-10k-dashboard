"""Microsoft (MSFT) 10-K Deep-Dive dashboard – FY17–FY26.

Run locally:  streamlit run app.py
Data: Microsoft Form 10-K FY18/20/22/24/26 (latest restated values), $mm unless stated.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from metrics import cagr, load

st.set_page_config(page_title="MSFT 10-K Deep-Dive", page_icon="📊", layout="wide")

NAVY, BLUE, GREY, GREYBLUE, GREEN = "#1F3864", "#4472C4", "#BFBFBF", "#7488A5", "#82A47C"
PALETTE = [NAVY, BLUE, GREY, GREYBLUE, GREEN, "#8FAADC", "#D9D9D9", "#2F5597"]
SEG_NAMES = {"PBP": "Productivity & Business Processes", "IC": "Intelligent Cloud", "MPC": "More Personal Computing"}


@st.cache_data
def get_data():
    return load()


df_all, seg_all, prod = get_data()


# ---------------- formatting helpers ----------------
def bn(v, dec=1):
    return f"${v / 1000:,.{dec}f}bn"


def pct(v, dec=1, signed=False):
    if v is None or pd.isna(v):
        return "–"
    return f"{v * 100:+.{dec}f}%" if signed else f"{v * 100:.{dec}f}%"


def layout(fig, title, yfmt=None, height=360, legend=True):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=NAVY)),
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hovermode="x unified",
        showlegend=legend,
        legend=dict(orientation="h", yanchor="top", y=-0.12, x=0),
        font=dict(family="Arial", size=12),
    )
    fig.update_xaxes(showgrid=False, type="category")
    fig.update_layout(yaxis=dict(showgrid=True, gridcolor="#EEEEEE", zeroline=False, tickformat=yfmt))
    return fig


# ---------------- sidebar ----------------
st.sidebar.header("Filters")
years = df_all.fiscal_year.tolist()
y0, y1 = st.sidebar.select_slider(
    "Fiscal years", options=years, value=(years[0], years[-1]), format_func=lambda y: f"FY{y % 100:02d}"
)
df = df_all[(df_all.fiscal_year >= y0) & (df_all.fiscal_year <= y1)].reset_index(drop=True)
seg = seg_all[(seg_all.fiscal_year >= y0) & (seg_all.fiscal_year <= y1)]
st.sidebar.caption("Fiscal year ends June 30. $ in millions in the data files; charts in $bn.")
st.sidebar.markdown(
    "**Sources**  \nMicrosoft Form 10-K FY18, FY20, FY22, FY24, FY26 (latest restated values); DEF 14A 2026; own analysis."
)

last, prev = df_all.iloc[-1], df_all.iloc[-2]

# ---------------- header ----------------
st.title("Microsoft (MSFT) – 10-K Deep-Dive, FY17–FY26")
n_yrs = len(df) - 1
rev_cagr = cagr(df.revenue.iloc[0], df.revenue.iloc[-1], n_yrs) if n_yrs > 0 else None
st.markdown(
    f"Revenue grew **{pct(last.revenue_growth)}** in FY26 to **{bn(last.revenue)}** "
    f"({pct(rev_cagr)} CAGR {df.fy.iloc[0]}–{df.fy.iloc[-1]}); operating margin reached **{pct(last.operating_margin)}**, "
    f"while AI capex of **{bn(last.capex)}** ({pct(last.capex_pct)} of revenue) cut unlevered FCF to **{bn(last.fcf)}**."
)

k = st.columns(6)
k[0].metric("Revenue FY26", bn(last.revenue), pct(last.revenue_growth, signed=True) + " YoY")
k[1].metric(
    "Operating income", bn(last.operating_income), pct(last.operating_income / prev.operating_income - 1, signed=True) + " YoY"
)
k[2].metric("Operating margin", pct(last.operating_margin), f"{(last.operating_margin - prev.operating_margin) * 1e4:+.0f} bps")
k[3].metric("Diluted EPS", f"${last.diluted_eps:.2f}", pct(last.eps_growth, signed=True) + " YoY")
k[4].metric(
    "Microsoft Cloud", bn(last.microsoft_cloud), pct(last.microsoft_cloud / prev.microsoft_cloud - 1, signed=True) + " YoY"
)
k[5].metric("Capex", bn(last.capex), pct(last.capex / prev.capex - 1, signed=True) + " YoY", delta_color="inverse")

tabs = st.tabs(["Revenue", "Profitability", "Cash flow & capital", "Balance sheet", "Data"])

# ================= Revenue =================
with tabs[0]:
    c1, c2 = st.columns(2)
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.7, 0.3], vertical_spacing=0.06)
    fig.add_bar(
        x=df.fy,
        y=df.revenue / 1000,
        name="Revenue ($bn)",
        marker_color=NAVY,
        text=(df.revenue / 1000).round(0),
        textposition="outside",
        cliponaxis=False,
        row=1,
        col=1,
    )
    fig.add_scatter(
        x=df.fy,
        y=df.revenue_growth,
        name="YoY growth",
        mode="lines+markers+text",
        line=dict(color=GREEN, width=2.5),
        text=[pct(v, 0) if pd.notna(v) else "" for v in df.revenue_growth],
        textposition="top center",
        cliponaxis=False,
        hovertemplate="%{y:.1%}",
        row=2,
        col=1,
    )
    layout(fig, "Revenue ($bn) and YoY growth", height=400)
    fig.update_yaxes(tickformat=".0%", range=[0, 0.3], showgrid=False, row=2, col=1)
    c1.plotly_chart(fig, width="stretch")

    fig = go.Figure()
    for name, col, c in (
        ("Microsoft Cloud (recurring)", "microsoft_cloud", NAVY),
        ("Other services", "other_services", BLUE),
        ("Products (point in time)", "product_revenue", GREY),
    ):
        fig.add_bar(
            x=df.fy,
            y=df[col] / df.revenue,
            name=name,
            marker_color=c,
            text=[pct(v, 0) for v in df[col] / df.revenue],
            textposition="inside",
        )
    fig.update_layout(barmode="stack")
    c2.plotly_chart(layout(fig, "Revenue by type (% of total)", ".0%"), width="stretch")
    c2.caption("FY17 Microsoft Cloud excludes LinkedIn commercial (definition before FY19). Own classification.")

    c3, c4 = st.columns(2)
    s = seg[seg.basis != "FY24 old basis (like-for-like bridge)"]
    fig = go.Figure()
    for i, (code, name) in enumerate(SEG_NAMES.items()):
        sd = s[s.segment == code]
        fig.add_bar(x="FY" + (sd.fiscal_year % 100).astype(str), y=sd.revenue / 1000, name=name, marker_color=PALETTE[i])
    fig.update_layout(barmode="stack")
    cats = sorted(s.fiscal_year.unique().tolist())
    if 2024 in cats and cats[0] < 2024:
        fig.add_vline(x=cats.index(2024) - 0.5, line_dash="dot", line_color=GREYBLUE)
    c3.plotly_chart(layout(fig, "Revenue by segment ($bn)"), width="stretch")
    c3.caption(
        "FY17–FY23 as previously reported; FY24–FY26 recast for the FY25 realignment (M365 Commercial moved into PBP). "
        "Dotted line = basis change."
    )

    fy26 = prod[prod.fiscal_year == 2026].sort_values("revenue")
    fy25 = prod[prod.fiscal_year == 2025].set_index("product_line").revenue
    fig = go.Figure(
        go.Bar(
            y=fy26.product_line,
            x=fy26.revenue / 1000,
            orientation="h",
            marker_color=NAVY,
            text=[
                f"{v / 1000:.1f}  ({(v / fy25[p] - 1) * 100:+.0f}%)" for p, v in zip(fy26.product_line, fy26.revenue, strict=True)
            ],
            textposition="outside",
            cliponaxis=False,
        )
    )
    layout(fig, "FY26 revenue by product line ($bn, YoY)", legend=False, height=400)
    fig.update_xaxes(type="linear", range=[0, fy26.revenue.max() / 1000 * 1.35], showgrid=False, showticklabels=False)
    fig.update_yaxes(type="category", showgrid=False)
    c4.plotly_chart(fig, width="stretch")

# ================= Profitability =================
with tabs[1]:
    c1, c2 = st.columns(2)
    fig = go.Figure()
    for name, col, c in (
        ("Gross margin", "gross_margin", NAVY),
        ("Operating margin", "operating_margin", BLUE),
        ("Net margin", "net_margin", GREYBLUE),
    ):
        fig.add_scatter(x=df.fy, y=df[col], name=name, mode="lines+markers", line=dict(color=c, width=2.5))
    c1.plotly_chart(layout(fig, "Margins", ".0%"), width="stretch")
    c1.caption("FY18 net margin reflects the $13.7bn TCJA transition-tax charge (ETR 54.6%).")

    fig = go.Figure()
    for name, col, c in (
        ("Cost of revenue", "cost_of_revenue", NAVY),
        ("R&D", "research_development", BLUE),
        ("Sales & marketing", "sales_marketing", GREY),
        ("G&A", "general_admin", GREYBLUE),
    ):
        fig.add_scatter(x=df.fy, y=df[col] / df.revenue, name=name, mode="lines+markers", line=dict(color=c, width=2.5))
    c2.plotly_chart(layout(fig, "Cost lines (% of revenue)", ".0%"), width="stretch")

    c3, c4 = st.columns(2)
    sd = seg[seg.basis != "FY24 old basis (like-for-like bridge)"].copy()
    sd["margin"] = sd.operating_income / sd.revenue
    fig = go.Figure()
    for i, (code, name) in enumerate(SEG_NAMES.items()):
        x = sd[sd.segment == code]
        fig.add_scatter(
            x="FY" + (x.fiscal_year % 100).astype(str),
            y=x.margin,
            name=name,
            mode="lines+markers",
            line=dict(color=PALETTE[i], width=2.5),
        )
    c3.plotly_chart(layout(fig, "Segment operating margin", ".0%"), width="stretch")

    fig = go.Figure()
    fig.add_bar(
        x=df.fy,
        y=df.diluted_eps,
        name="Diluted EPS ($)",
        marker_color=NAVY,
        text=[f"{v:.2f}" for v in df.diluted_eps],
        textposition="outside",
    )
    fig.add_scatter(x=df.fy, y=df.etr, name="Effective tax rate", yaxis="y2", mode="lines+markers", line=dict(color=GREEN))
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", tickformat=".0%", showgrid=False, range=[0, 0.6], dtick=0.1))
    c4.plotly_chart(layout(fig, "Diluted EPS and effective tax rate"), width="stretch")

    if len(df) >= 2:
        a, b = df.iloc[-2], df.iloc[-1]
        bridge = {
            n: -((b[c] / b.revenue) - (a[c] / a.revenue))
            for n, c in (
                ("Cost of revenue", "cost_of_revenue"),
                ("R&D", "research_development"),
                ("S&M", "sales_marketing"),
                ("G&A", "general_admin"),
                ("Impairment", "impairment_restructuring"),
            )
        }
        bridge = {n: v for n, v in bridge.items() if abs(v) >= 0.0005}
        fig = go.Figure(
            go.Waterfall(
                x=[a.fy + " margin"] + list(bridge) + [b.fy + " margin"],
                measure=["absolute"] + ["relative"] * len(bridge) + ["total"],
                y=[a.operating_margin * 100] + [v * 100 for v in bridge.values()] + [b.operating_margin * 100],
                text=[f"{a.operating_margin * 100:.1f}"]
                + [f"{v * 100:+.1f}" for v in bridge.values()]
                + [f"{b.operating_margin * 100:.1f}"],
                textposition="outside",
                connector=dict(line=dict(color=GREY)),
                increasing=dict(marker_color=GREEN),
                decreasing=dict(marker_color="#C0504D"),
                totals=dict(marker_color=NAVY),
            )
        )
        layout(fig, f"Operating margin bridge {a.fy} → {b.fy} (pp)", legend=False, height=330)
        lo = min(a.operating_margin, b.operating_margin) * 100
        fig.update_yaxes(range=[lo - 4, max(a.operating_margin, b.operating_margin) * 100 + 3])
        st.plotly_chart(fig, width="stretch")

# ================= Cash flow & capital =================
with tabs[2]:
    c1, c2 = st.columns(2)
    fig = go.Figure()
    fig.add_bar(x=df.fy, y=df.cfo / 1000, name="Cash from operations", marker_color=NAVY)
    fig.add_bar(x=df.fy, y=df.capex / 1000, name="Capex", marker_color=BLUE)
    fig.add_scatter(x=df.fy, y=df.dna / 1000, name="D&A", mode="lines+markers", line=dict(color=GREEN, width=2.5))
    fig.update_layout(barmode="group")
    c1.plotly_chart(layout(fig, "CFO, capex and D&A ($bn)"), width="stretch")

    fig = go.Figure()
    fig.add_bar(
        x=df.fy,
        y=df.fcf / 1000,
        name="Unlevered FCF (spec formula)",
        marker_color=NAVY,
        text=(df.fcf / 1000).round(1),
        textposition="outside",
    )
    fig.add_scatter(
        x=df.fy,
        y=df.cfo_minus_capex / 1000,
        name="CFO − capex (reported)",
        mode="lines+markers",
        line=dict(color=GREYBLUE, dash="dot"),
    )
    c2.plotly_chart(layout(fig, "Free cash flow ($bn)"), width="stretch")
    c2.caption(
        "FCF = EBIT × (1 − t) + D&A − capex − ΔNWC; t excludes TCJA (FY18) and IP-transfer (FY19, FY22) items; "
        "NWC excludes capex payables."
    )

    c3, c4 = st.columns(2)
    fig = go.Figure()
    fig.add_bar(x=df.fy, y=df.buybacks_program / 1000, name="Buybacks", marker_color=NAVY)
    fig.add_bar(x=df.fy, y=df.dividends_paid / 1000, name="Dividends", marker_color=BLUE)
    fig.update_layout(barmode="stack")
    c3.plotly_chart(layout(fig, "Shareholder returns ($bn)"), width="stretch")

    fig = go.Figure()
    fig.add_scatter(x=df.fy, y=df.capex_pct, name="Capex % of revenue", mode="lines+markers", line=dict(color=NAVY, width=2.5))
    fig.add_scatter(x=df.fy, y=df.fcf_conversion, name="FCF / NOPAT", mode="lines+markers", line=dict(color=BLUE, width=2.5))
    c4.plotly_chart(layout(fig, "Capital intensity vs cash conversion", ".0%"), width="stretch")

# ================= Balance sheet =================
with tabs[3]:
    c1, c2 = st.columns(2)
    fig = go.Figure()
    for name, col, c in (
        ("Cash & ST investments", "liquidity", NAVY),
        ("PP&E, net", "ppe_net", BLUE),
        ("Goodwill & intangibles", None, GREY),
        ("Other assets", None, GREYBLUE),
    ):
        if col:
            y = df[col]
        elif name.startswith("Goodwill"):
            y = df.goodwill + df.intangibles
        else:
            y = df.total_assets - df.liquidity - df.ppe_net - df.goodwill - df.intangibles
        fig.add_bar(x=df.fy, y=y / 1000, name=name, marker_color=c)
    fig.update_layout(barmode="stack")
    c1.plotly_chart(layout(fig, "Total assets composition ($bn)"), width="stretch")

    fig = go.Figure()
    fig.add_bar(x=df.fy, y=df.net_debt / 1000, name="Net debt / (net cash)", marker_color=NAVY)
    fig.add_bar(x=df.fy, y=df.net_debt_incl_leases / 1000, name="Net debt incl. leases", marker_color=GREYBLUE)
    fig.update_layout(barmode="group")
    c2.plotly_chart(layout(fig, "Net debt ($bn; negative = net cash)"), width="stretch")

    c3, c4 = st.columns(2)
    fig = go.Figure()
    fig.add_scatter(x=df.fy, y=df.roic, name="ROIC", mode="lines+markers", line=dict(color=NAVY, width=2.5))
    fig.add_scatter(x=df.fy, y=df.roe, name="ROE", mode="lines+markers", line=dict(color=BLUE, width=2.5))
    c3.plotly_chart(layout(fig, "Returns on capital", ".0%"), width="stretch")
    c3.caption("ROIC = NOPAT / avg. (debt + equity − cash & ST investments).")

    ratios = pd.DataFrame(
        {
            "Current ratio (x)": [f"{v:.2f}x" for v in df.current_ratio],
            "Net debt / Adj. EBITDA (x)": [f"({abs(v):.2f}x)" if v < 0 else f"{v:.2f}x" for v in df.net_debt_to_ebitda],
            "Debt / equity (x)": [f"{v:.2f}x" for v in df.debt_to_equity],
            "GW + intangibles / assets": [pct(v) for v in (df.goodwill + df.intangibles) / df.total_assets],
            "DSO (days)": [f"{v:.0f}" for v in df.dso],
        },
        index=df.fy.tolist(),
    ).T
    c4.markdown("**Key ratios**")
    c4.dataframe(ratios, width="stretch")

# ================= Data =================
with tabs[4]:
    st.markdown("Summary P&L and cash flow ($mm). Download the full data below.")
    labels = {
        "revenue": "Revenue",
        "gross_profit": "Gross profit",
        "operating_income": "Operating income",
        "net_income": "Net income",
        "diluted_eps": "Diluted EPS ($)",
        "microsoft_cloud": "Microsoft Cloud revenue",
        "cfo": "Cash from operations",
        "capex": "Capex",
        "fcf": "Unlevered FCF (own)",
        "adj_ebitda": "Adj. EBITDA (own)",
        "net_debt": "Net debt / (net cash)",
        "equity": "Stockholders' equity",
    }
    show = df.set_index("fy")[list(labels)].rename(columns=labels).T
    st.dataframe(show.style.format(lambda v: f"{v:,.2f}" if abs(v) < 100 else f"{v:,.0f}"), width="stretch", height=460)
    st.download_button(
        "Download all metrics (CSV)", df_all.to_csv(index=False).encode(), "msft_fy17_fy26_metrics.csv", "text/csv"
    )
    with st.expander("Definitions and caveats"):
        st.markdown(
            "- **Segments:** FY17–FY23 as previously reported; FY24–FY26 recast for the FY25 realignment. "
            "`segments.csv` also holds FY24 on the old basis for like-for-like growth.\n"
            "- **Microsoft Cloud:** FY17 excludes LinkedIn commercial (definition before FY19).\n"
            "- **D&A:** cash-flow line 'Depreciation, amortization, and other' (FY24 recast in the FY26 10-K).\n"
            "- **Capex:** additions to PP&E (cash); excludes finance-lease assets.\n"
            "- **EBITDA / Adj. EBITDA / FCF / ROIC:** not reported by Microsoft – own analysis."
        )
