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
st.info("AI-assisted, audited summary: added in Part F.")
