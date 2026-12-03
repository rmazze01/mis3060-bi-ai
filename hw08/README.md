# HW8: Wildcat Capital Insights (Streamlit)

**Live app:** https://mis3060-bi-ai-hw08-wildcat-insights-rmazze01.streamlit.app

_Deployment check (Dec 3, 2026): all four pages load in a private/incognito window without signing in. See `screenshots/05_deployed_growth.png` to `08_deployed_about.png`._

**Author:** Rose Mazzeo · MIS3060 Business Intelligence with AI · Villanova University

My Assignment 7 Power BI report ("Where did AUM growth come from: markets or new money?") rebuilt as a multi-page Streamlit app on the Wildcat Capital Clean data, with advisor and client drill-downs, a tested KPI module and a public deployment.

---

## Pages

| Page | Question it answers | Assignment 7 page it replaces or extends |
|---|---|---|
| **Growth Overview** | Where did this year's AUM growth come from, market change or new money, and which tiers and regions drove it? | **Replaces** Power BI Page 1 (same KPI cards, flows-vs-market chart, tier and region splits) and **adds** an AUM trend |
| **Advisor Explorer** | How is each advisor doing compared with the firm, and who are one advisor's largest clients? | **Extends** Power BI Page 2 (segment drill-through): the same KPI cards, AUM-by-month line and top 10 clients, now for one advisor, plus a scorecard of all advisors |
| **Client Explorer** | Which clients match my filters, and how has one client done against their benchmark? | **New:** client list with CSV download and a return-vs-benchmark view |
| **About** | How is each number defined, what are the data's limits, and can I trust the summary? | **New:** KPI definitions, limitations, audited AI-assisted summary |

**Shared sidebar filters** (Year, Client tier, Region) apply to every page and keep their values when you switch pages. Every page shows the active filters in a caption. The design plan is in [`spec.md`](spec.md), and the Power BI screenshots and side-by-side image are in [`design/`](design/).

## Folder structure

```
hw08/
├── streamlit_app.py        # entry point: page config, cached data load, shared sidebar, st.navigation
├── app_pages/              # growth_overview.py, advisor_explorer.py, client_explorer.py, about.py
├── wildcat/
│   ├── data.py             # load_tables(), build_monthly(), client_snapshots()
│   └── metrics.py          # KPI functions (no Streamlit code)
├── tests/test_metrics.py   # pytest tests against Assignment 6 values
├── conftest.py             # empty: lets pytest find wildcat/
├── data/wildcat/*.csv      # the six Wildcat Capital Clean CSVs
├── design/                 # Assignment 7 screenshots, side-by-side image
├── screenshots/            # one screenshot per app page (2024 defaults)
├── .streamlit/config.toml  # theme (also copied to the repo root for Community Cloud)
├── requirements.txt
├── spec.md
└── claude/ai_use_log.md
```

## How to run locally

From the `hw08` folder, with the virtual environment active (Windows PowerShell):

```powershell
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app opens at http://localhost:8501. Press Ctrl+C in the terminal to stop it.

## How to test

```powershell
python -m pip install pytest
pytest -q
```

Output (all tests pass):

```
.....................                                                    [100%]
21 passed in 1.03s
```

The tests call `wildcat/metrics.py` directly, not the app, and check:
- 2024 firm KPIs: Ending AUM, Total Fees, Net Flows, Effective Fee Rate (bps)
- the 2024 growth split (Market Change, Organic Growth)
- one tier (Retail) and one region (Northeast)
- a **trap test**: Ending AUM is *not* the sum of monthly AUM
- a **first-year test**: 2020 has no prior year (NaN, shown as "n/a")
- suspect returns excluded from weighted alpha, the Alpha Signal thresholds, and the `money()` format

**Do the tests catch mistakes?** I temporarily changed `ending_aum()` to add up every month's AUM. Six tests failed, including the trap test. With the correct code restored, all 21 pass.

## Reconciliation: app vs Assignment 6 vs Power BI (2024, all tiers, all regions)

| KPI | On screen (Streamlit) | Assignment 6 verified value | Assignment 7 Power BI card | Match |
|---|---|---|---|---|
| Ending AUM | $12.73B (+19.6% YoY) | $12,729,572,078.86 (YoY 19.583%) | $12,729,572,079 · 19.58% | ✓ |
| Market Change | $2.01B | $2,007,087,286.60 | $2,007,087,287 | ✓ |
| Organic Growth Rate | 0.73% | 0.7282% | 0.73% | ✓ |

Net Flows also match: $77.5M on screen vs $77,513,055.26 (Assignment 6) and $77,513,055 (Power BI). The chart titles match the Power BI insight titles: "Market change drove 96.3% of 2024 AUM growth", "Retail … 51.6% of its 2024 growth" and "Northeast produced 35.3% of 2024 AUM growth ($735.3M)". See `screenshots/01_growth_overview.png` and `design/side_by_side_growth.png`.

## Claude Code review findings

_Added in Part F._

## Known limitations

- **Synthetic data:** Wildcat Capital is a teaching dataset, not a real firm.
- **Market Change is not a market return:** it is the part of the AUM change that net flows do not explain (performance, fees, other cash effects), and in 2021–2023 it also includes clients who joined or left.
- **2020 has no prior year**, so YoY %, Market Change and Organic Growth show "n/a" and the growth split charts are hidden for 2020.
- **Suspect returns** are excluded from AUM-Weighted Alpha, and the Client Explorer hides those clients by default.
- **Advisor flag threshold (±2 bps)** is my choice: the 2024 gaps run from −3.4 to +8.2 bps.
- **Two fee rates:** Effective Fee Rate (45.53 bps, ÷ fee basis) and Fee Yield (43.15 bps, ÷ snapshot AUM) differ because 6% of 2024 client-months have a snapshot but no fee row (see Assignment 6).
- **Cold start:** on Streamlit Community Cloud the app sleeps when unused. The first load after waking takes about 20–30 seconds while the CSVs are read.
