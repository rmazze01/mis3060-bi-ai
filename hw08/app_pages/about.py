"""About: KPI definitions, data limitations and the audited AI-assisted summary."""

import streamlit as st

from wildcat import metrics as m

ctx = st.session_state["wc"]

st.title("About this app")
st.caption(ctx["caption"])

st.markdown(
    """
**Wildcat Capital Insights** rebuilds my Assignment 7 Power BI report
("Where did AUM growth come from: markets or new money?") as a Streamlit app,
and adds advisor and client drill-downs. Every number comes from the functions
in `wildcat/metrics.py`, which are tested against my Assignment 6 verified values.
"""
)

st.subheader("KPI definitions")
st.markdown(
    f"""
| KPI | Definition | Type |
|---|---|---|
| Ending AUM | AUM in the last month of the selection, summed across clients in that month only | Balance |
| Ending AUM LY | Ending AUM of the year before | Balance |
| AUM YoY % | (Ending AUM − Ending AUM LY) ÷ Ending AUM LY | Rate |
| Ending Clients | Clients with AUM in the last month of the selection | Balance |
| Avg AUM per Client | Ending AUM ÷ Ending Clients | Rate |
| Total Fees | Fee dollars, summed over the months selected | Flow |
| Net Flows | Deposits − Withdrawals only, summed | Flow |
| Market Change | (Ending AUM − Ending AUM LY) − Net Flows | Derived |
| Organic Growth Rate | Net Flows ÷ Ending AUM LY | Rate |
| Effective Fee Rate (bps) | Fees × 12 × 10,000 ÷ fee basis (AUM the fees were charged on) | Rate |
| Fee Yield (bps) | Fees × 12 × 10,000 ÷ sum of monthly AUM | Rate |
| AUM-Weighted Alpha | Σ(AUM × active alpha YTD) ÷ Σ AUM, last month only, suspect returns excluded | Balance |
| Alpha Signal | Outperforming if alpha ≥ +{m.OUTPERFORM_AT:.0%}, Lagging if ≤ {m.LAG_AT:.0%}, else In line | Label |
| Gap vs firm (bps) | Advisor fee rate − firm fee rate (same filters); flagged at ±{m.GAP_FLAG_BPS} bps | Rate |

Rates are always recomputed from sums, never averaged. The first year in the data (2020)
has no prior year, so its YoY %, Market Change and Organic Growth show **n/a**, not 0.
"""
)

st.subheader("Data limitations")
st.markdown(
    """
- **Synthetic data:** the Wildcat Capital Clean dataset is made up for teaching; it describes no real firm or clients.
- **Market Change is not a market return:** it is whatever part of the AUM change net flows do not explain,
  so it also includes fees, dividends and other cash effects. In 2021–2023 it also includes the balances of
  clients who joined or left (none joined or left in 2024).
- **Suspect returns:** some snapshots are flagged `is_return_suspect = 1`. They are excluded from AUM-Weighted
  Alpha, and the Client Explorer hides those clients by default.
- **Monthly grain:** AUM is a month-end snapshot, so the app cannot show changes within a month.
"""
)

st.subheader("Summary for the managing director")
st.caption(
    "AI-assisted and audited: drafted by Claude from my verified 2024 numbers, edited by me, and every "
    "number checked against the metric functions and tests below. Static text: no live AI calls. "
    "Firm level, 2024, all tiers and regions (it does not change with the sidebar filters)."
)

# The audited summary: my edited version of Claude's draft (135 words).
SUMMARY = (
    "Wildcat Capital ended 2024 with \\$12.73B in assets under management, up 19.6% from \\$10.64B a year "
    "earlier. Almost all of the \\$2.08B increase came from market change (\\$2.01B, or 96.3%). Net new "
    "money (deposits minus withdrawals) added only \\$77.5M, an organic growth rate of 0.73%. However "
    "Retail differs from HNW and UHNW as new money drove 51.6% of its growth. UHNW clients, who hold "
    "about three quarters of the firm's assets, grew almost entirely with the market. By region, the "
    "Northeast contributed the most to growth at 35.3% (\\$735.3M). Fees rose 15.0% to \\$48.7M, an "
    "effective rate of 45.5 bps, and the firm's AUM-weighted alpha of 1.45% is \"In line\" with "
    "benchmarks. The takeaway: 2024 growth was mostly market-driven, so a weaker market year would show "
    "how little new money the firm attracts outside Retail."
)
st.info(SUMMARY, icon=":material/verified:")

st.markdown("**Audit: where each number comes from**")
st.markdown(
    """
| Number in the summary | Metric function (`wildcat/metrics.py`) | Checked by |
|---|---|---|
| \\$12.73B Ending AUM | `ending_aum` | `test_firm_2024_kpis`; README reconciliation row 1 (Power BI \\$12,729,572,079) |
| +19.6%, from \\$10.64B | `growth_split` → `aum_yoy_pct`, `ending_aum_ly` | `test_growth_split_2024` |
| \\$2.08B increase | `growth_split` → `ending_aum − ending_aum_ly` | `test_growth_split_2024` (net flows + market change = AUM change) |
| \\$2.01B market change, 96.3% of growth | `growth_split` → `market_change` | `test_growth_split_2024`; README reconciliation row 2; Power BI waterfall title |
| \\$77.5M net flows, 0.73% organic growth | `net_flows`; `growth_split` → `organic_growth_rate` | `test_firm_2024_kpis`; `test_growth_split_2024`; README reconciliation row 3 |
| Retail: 51.6% of growth from new money | `growth_split` on Retail (net flows ÷ AUM change) | `test_segment_retail_2024` (\\$44.18M ÷ \\$85.66M); Power BI tier chart title |
| UHNW: about three quarters of AUM, growth almost all market | `ending_aum`, `growth_split` on UHNW | Assignment 7 `kpi_reconciliation.csv`, UHNW rows (\\$9.65B of \\$12.73B = 76%; net flows 0.5% of growth) |
| Northeast: 35.3% of growth (\\$735.3M) | `growth_split` on each region | `test_segment_northeast_2024`; Assignment 7 region rows; Power BI region chart title |
| Fees \\$48.7M, up 15.0% | `total_fees` | `test_firm_2024_kpis` (\\$48,714,005.93); ICE 13 Checkpoint 2b (+15.0%) |
| 45.5 bps effective fee rate | `effective_fee_rate_bps` | `test_firm_2024_kpis` (45.53 bps) |
| 1.45% alpha, "In line" | `weighted_alpha`, `alpha_signal` | `test_firm_2024_clients_yield_alpha` |
"""
)
