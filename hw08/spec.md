# HW8 App Spec: Wildcat Capital Insights (Streamlit)

**Author:** Rose Mazzeo · MIS3060 · Extends Assignment 7 (Power BI) and ICE 13

**Managing director's request:** "Give us one app where we can see how the firm, each advisor and each client is doing — and trust the numbers."

The app rebuilds my Assignment 7 Power BI report ("Where did AUM growth come from: markets or new money?") as a multi-page Streamlit app. It adds advisor and client drill-downs, a tested KPI module and a public deployment.

---

## 1. Users and questions

| Page | Who opens it | The one question it answers |
|---|---|---|
| **Growth Overview** | Managing director, leadership team | Where did this year's AUM growth come from: market change or new money, and which client tiers and regions drove it? |
| **Advisor Explorer** | Managing director, practice leads, advisors | How is each advisor doing (AUM, clients, fee rate) compared with the firm, and who are one advisor's largest clients? |
| **Client Explorer** | Advisors, client service team | Which clients match my filters, and how has one client's portfolio done against its benchmark? |
| **About** | Anyone using the app, plus graders and auditors | How is each number defined, what are the data's limits, and can I trust the summary? |

---

## 2. Design from Power BI (Assignment 7 → Streamlit)

Screenshots of the Assignment 7 report pages are in `design/`:
- `design/pbi_page1_growth.png`: Page 1, "Where did AUM growth come from: markets or new money?"
- `design/pbi_page2_segment.png`: Page 2, the segment drill-through page

Element mapping used throughout: card → `st.metric`, slicer → sidebar widget, chart → Plotly, table → `st.dataframe`, report page → app page (`st.Page`).

### Power BI Page 1: Growth (→ **Growth Overview** page)

| Power BI visual | Streamlit element | Keep / Add / Change |
|---|---|---|
| Year slicer (buttons 2020–2024) | Sidebar `st.select_slider` "Year" (`key="year"`) | **Change:** moves to the shared sidebar so it applies to every page |
| Region slicer (dropdown) | Sidebar `st.multiselect` "Region" (`key="regions"`) | **Change:** shared sidebar; multi-select instead of single |
| *(no tier slicer on Page 1)* | Sidebar `st.multiselect` "Client tier" (`key="tiers"`) | **Add:** the assignment requires a tier filter on every page |
| KPI card row: Ending AUM, AUM YoY %, Net Flows, Market Change, Organic Growth Rate | 4 × `st.metric`: Ending AUM (YoY % as the delta), Net Flows, Market Change, Organic Growth Rate | **Change:** AUM YoY % becomes the delta arrow on the Ending AUM card instead of its own card |
| Waterfall: Net flows → Market change → Total (insight title "Market change drove 96.3% of 2024 AUM growth…") | Plotly `go.Waterfall` with an insight title built from the numbers | Keep. The title is computed in Python, so it updates with the filters, like the Assignment 7 DAX title measures |
| 100% stacked bar by client tier: Net Flows vs Market Change share of growth | Plotly horizontal 100% stacked bar, sorted | Keep |
| Stacked bar by region: Net Flows + Market Change ($) | Plotly horizontal stacked bar, sorted largest to smallest, from zero | Keep |
| Text box: Market Change definition and caveat | `st.caption` under the waterfall | Keep (also repeated on the About page) |
| *(no AUM trend on Page 1)* | Plotly line chart: monthly AUM over all years, selected year highlighted | **Add:** the assignment requires an AUM trend |

### Power BI Page 2: Segment drill-through (→ **Advisor Explorer** drill-down, plus the sidebar tier filter)

In Power BI, you right-click a client tier on Page 1 to reach Page 2. In Streamlit, the sidebar tier filter does that job on every page. The Page 2 layout (KPI cards, AUM-by-month line, top 10 clients) is reused for the one-advisor drill-down.

| Power BI visual | Streamlit element | Keep / Add / Change |
|---|---|---|
| Back button + drill-through | Sidebar navigation (`st.navigation`) + sidebar tier filter | **Change:** Streamlit has no drill-through; filters and pages replace it |
| Subtitle card "Segment: Retail \| Year: 2024" | `st.caption` with the active filters on every page | **Change:** every page shows it, not only the drill-through page |
| KPI cards: Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha, Alpha Signal | `st.metric` row for the selected advisor | Keep (applied to one advisor) |
| Line: Segment AUM by month | Plotly line: the advisor's monthly AUM in the selected year | Keep |
| Table: Top 10 clients in the segment by AUM (data bars) | `st.dataframe` with `st.column_config` (dollar format + `ProgressColumn` instead of data bars) | Keep; **change** data bars to a progress column |

### Added beyond Power BI

| Addition | Where | Why |
|---|---|---|
| Advisor scorecard table (all advisors: Ending AUM, clients, fee rate, gap vs firm, flag) | Advisor Explorer | Compare all advisors at a glance |
| `selectbox` drill into one advisor | Advisor Explorer | Advisor-level detail that the Power BI report did not have |
| Client list with page-only filters (risk profile, AUM range, exclude suspect returns) | Client Explorer | Client-level view |
| CSV `st.download_button` | Client Explorer (and the advisor scorecard) | Lets users take the filtered list into Excel |
| One-client detail: return vs benchmark (YTD) by month | Client Explorer | Answers "how is each client doing" |
| Empty-state messages (`st.warning` + `st.stop`) | All pages | No tracebacks or blank charts |
| `pytest` tests on the KPI module | `tests/test_metrics.py` | Proves the numbers match Assignment 6 |
| About page with definitions, limitations and an audited AI-assisted summary | About | Trust in the numbers |

---

## 3. Data plan

### Tables and grain

| Table (built in `wildcat/data.py`) | Grain | Built from | Used by |
|---|---|---|---|
| `monthly` (`build_monthly()`) | month × client tier × advisor (**4,500 rows**: 60 months × 3 tiers × 25 advisors) | `fact_portfolio_snapshot`, `fact_fees`, `fact_transactions`, `dim_client`, `dim_advisor` | Growth Overview, Advisor scorecard, advisor KPIs and trend |
| `clients` (`client_snapshots()`) | client × month (**129,547 rows**, 2,500 clients) with client name, tier, risk profile, advisor, region, benchmark name | `fact_portfolio_snapshot`, `dim_client`, `dim_advisor`, `dim_benchmark` | Advisor top 10 clients, Client Explorer list and detail |

Both are loaded **once** through `@st.cache_data` wrappers in `streamlit_app.py`. Pages never re-read the CSV files.

### Columns in `monthly`

`month, year, client_tier, advisor_id, advisor, region, ending_aum, clients, fees, fee_basis, net_flows, alpha_num, alpha_den`. Here `alpha_num` = sum of `aum × active_alpha_ytd` and `alpha_den` = sum of `aum`, both **only for rows with `is_return_suspect = 0`**.

### Balances vs flows

| Measure | Type | Rule |
|---|---|---|
| Ending AUM, Ending AUM LY | **Balance** | Last month in the selection with AUM; summed across clients/tiers/advisors **within that month only, never across months** |
| Ending Clients | **Balance** | Clients with AUM in the last month of the selection (summed across tier × advisor groups; each client belongs to one tier and one advisor) |
| AUM-Weighted Alpha | **Balance** | Last month only: `alpha_num ÷ alpha_den`; suspect returns excluded |
| Total Fees | **Flow** | Summed over the months selected |
| Net Flows | **Flow** | Summed; **Deposits − Withdrawals only** (dividends, buys, sells etc. excluded) |
| Effective Fee Rate (bps) | **Rate** | Recomputed from sums: fees × 12 × 10,000 ÷ fee basis |
| Fee Yield (bps) | **Rate** | Recomputed from sums: fees × 12 × 10,000 ÷ sum of monthly AUM |
| AUM YoY %, Organic Growth Rate | **Rate** | Recomputed from the balances and flows above; **NaN (no prior year) for 2020**, not 0 |
| Market Change | **Derived** | (Ending AUM − Ending AUM LY) − Net Flows; NaN for 2020 |
| Avg AUM per Client | **Rate** | Ending AUM ÷ Ending Clients |

Rates are **never averaged** across rows.

### Thresholds and rules I chose

- **Alpha Signal** (same thresholds as Assignment 6/7): weighted alpha ≥ +2.0% → "Outperforming"; ≤ −2.0% → "Lagging"; otherwise "In line"; no alpha → blank.
- **Advisor gap vs firm**: advisor effective fee rate − firm effective fee rate (bps, same filters). **Flag**: "Below firm" if the gap ≤ −2 bps, "Above firm" if ≥ +2 bps, else "In line". (2 bps, not 5: in 2024 the gaps run from −3.4 to +8.2 bps, so 5 bps would flag only one advisor.)

---

## 4. Shared state

### Shared sidebar filters (all pages, created once in `streamlit_app.py`)

| Filter | Widget | `key=` in `st.session_state` | Default |
|---|---|---|---|
| Year | `st.select_slider` (2020–2024) | `year` | 2024 |
| Client tier | `st.multiselect` | `tiers` | all (HNW, Retail, UHNW) |
| Region | `st.multiselect` | `regions` | all five regions |

Because the sidebar is drawn in `streamlit_app.py` (before `st.navigation(...).run()`), the widgets keep their values when the user switches pages. Every page shows a caption such as `Year: 2024 | Tiers: HNW, Retail, UHNW | Regions: all`.

### Page-specific filters

| Page | Filter | Widget |
|---|---|---|
| Advisor Explorer | Advisor to drill into | `st.selectbox` (`key="advisor"`) |
| Client Explorer | Risk profile | `st.multiselect` |
| Client Explorer | Ending AUM range | `st.slider` (range) |
| Client Explorer | Exclude suspect returns | `st.checkbox` (default on) |
| Client Explorer | Client to view | `st.selectbox` |

### Empty states

If the shared filters leave no rows (for example, no tier selected), every page shows `st.warning("No data for this selection…")` and `st.stop()`. The same applies when the Client Explorer filters leave no clients.
