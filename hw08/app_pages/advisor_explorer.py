"""Advisor Explorer: scorecard for all advisors, then a drill into one advisor
(reuses the layout of the Assignment 7 segment drill-through page).
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat import metrics as m

ACCENT = "#118DFF"

ctx = st.session_state["wc"]
year = ctx["year"]
df = ctx["monthly"]                 # tier + region filtered, all years
df_year = df[df["year"] == year]

st.title("Advisor Explorer")
st.caption(ctx["caption"])

if df_year.empty:
    st.warning("No data for this selection. Please choose at least one client tier and one region in the sidebar.")
    st.stop()

# ---------------------------------------------------------------------------
# Scorecard: one row per advisor, compared with the firm (same filters)
# ---------------------------------------------------------------------------
firm_rate = m.effective_fee_rate_bps(df_year)

rows = []
for (advisor_id, advisor, region), one in df_year.groupby(["advisor_id", "advisor", "region"]):
    rate = m.effective_fee_rate_bps(one)
    gap = rate - firm_rate
    rows.append({
        "advisor": advisor,
        "region": region,
        "ending_aum": m.ending_aum(one),
        "clients": m.ending_clients(one),
        "fee_rate_bps": rate,
        "gap_bps": gap,
        "flag": m.fee_rate_gap_flag(gap),
    })
score = pd.DataFrame(rows).sort_values("ending_aum", ascending=False).reset_index(drop=True)
score["ending_aum_mm"] = score["ending_aum"] / 1e6

below = (score["flag"] == "Below firm").sum()
above = (score["flag"] == "Above firm").sum()
st.subheader(
    f"{below} of {len(score)} advisors charge at least {m.GAP_FLAG_BPS} bps below the firm's "
    f"{firm_rate:.1f} bps fee rate; {above} charge at least {m.GAP_FLAG_BPS} bps above it"
)
st.dataframe(
    score[["advisor", "region", "ending_aum_mm", "clients", "fee_rate_bps", "gap_bps", "flag"]],
    hide_index=True,
    width="stretch",
    column_config={
        "advisor": st.column_config.TextColumn("Advisor"),
        "region": st.column_config.TextColumn("Region"),
        "ending_aum_mm": st.column_config.NumberColumn("Ending AUM", format="$%.1fM"),
        "clients": st.column_config.NumberColumn("Clients", format="%d"),
        "fee_rate_bps": st.column_config.NumberColumn("Fee rate (bps)", format="%.1f"),
        "gap_bps": st.column_config.NumberColumn(
            "Gap vs firm (bps)", format="%+.1f",
            help=f"Advisor fee rate minus firm fee rate ({firm_rate:.1f} bps) for the same filters",
        ),
        "flag": st.column_config.TextColumn("Flag", help=f"Below/Above firm when the gap is {m.GAP_FLAG_BPS}+ bps"),
    },
)
st.download_button(
    "Download scorecard as CSV",
    data=score.drop(columns="ending_aum_mm").to_csv(index=False).encode("utf-8"),
    file_name=f"advisor_scorecard_{year}.csv",
    mime="text/csv",
)

# ---------------------------------------------------------------------------
# Drill into one advisor
# ---------------------------------------------------------------------------
st.divider()
options = score["advisor"].tolist()  # largest advisor first
# If the remembered advisor is no longer in the list (filters changed), start over.
if st.session_state.get("advisor") not in options:
    st.session_state.pop("advisor", None)
name = st.selectbox("Choose an advisor to drill into", options, key="advisor")

adv_all = df[df["advisor"] == name]           # all years, for YoY
adv_year = adv_all[adv_all["year"] == year]
s = m.growth_split(adv_all, year)
alpha = m.weighted_alpha(adv_year)

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric(
    "Ending AUM", m.money(s["ending_aum"]),
    delta=None if pd.isna(s["aum_yoy_pct"]) else f"{s['aum_yoy_pct']:+.1%} YoY",
)
k2.metric("Ending Clients", f"{m.ending_clients(adv_year):,}")
k3.metric("Avg AUM per Client", m.money(m.avg_aum_per_client(adv_year)))
k4.metric("Fee Yield (bps)", f"{m.fee_yield_bps(adv_year):.1f}")
k5.metric("AUM-Weighted Alpha", m.pct(alpha, 2), help="Last month of the year; suspect returns excluded.")
k6.metric("Alpha Signal", m.alpha_signal(alpha) or "n/a", help="Outperforming ≥ +2%, Lagging ≤ −2%, else In line.")

left, right = st.columns(2)

# Trend: the advisor's AUM by month in the selected year.
trend = adv_year.groupby("month", as_index=False)["ending_aum"].sum()
if pd.isna(s["aum_yoy_pct"]):
    title = f"{name}'s AUM by month, {year}"
else:
    title = f"{name}'s AUM {'grew' if s['aum_yoy_pct'] >= 0 else 'fell'} {abs(s['aum_yoy_pct']):.1%} in {year}"
fig = go.Figure(
    go.Scatter(
        x=trend["month"], y=trend["ending_aum"], mode="lines+markers", line=dict(color=ACCENT, width=3),
        customdata=trend["ending_aum"].map(m.money), hovertemplate="%{x|%b %Y}: %{customdata}<extra></extra>",
    )
)
fig.update_yaxes(tickprefix="$", exponentformat="B")
fig.update_xaxes(dtick="M1", tickformat="%b")
fig.update_layout(title=dict(text=title, font=dict(size=16)), height=380,
                  margin=dict(l=10, r=10, t=60, b=10), plot_bgcolor="rgba(0,0,0,0)")
left.plotly_chart(fig, width="stretch")

# Top 10 clients by AUM in the advisor's last month of the year.
cl = ctx["clients"]
cl = cl[(cl["advisor"] == name) & (cl["year"] == year) & (cl["aum"] > 0)]
if cl.empty:
    right.info("No client balances for this advisor with the current filters.")
else:
    last = cl[cl["month"] == cl["month"].max()]
    top10 = last.nlargest(10, "aum").copy()
    top10["aum_mm"] = top10["aum"] / 1e6
    share = top10["aum"].sum() / last["aum"].sum()
    right.markdown(f"**Top 10 clients hold {share:.0%} of {name}'s AUM**")
    right.dataframe(
        top10[["client_id", "client", "client_tier", "risk_profile", "aum_mm"]],
        hide_index=True,
        width="stretch",
        column_config={
            "client_id": st.column_config.NumberColumn("ID", format="%d"),
            "client": st.column_config.TextColumn("Client"),
            "client_tier": st.column_config.TextColumn("Tier"),
            "risk_profile": st.column_config.TextColumn("Risk profile"),
            "aum_mm": st.column_config.ProgressColumn(
                "Ending AUM", format="$%.2fM", min_value=0, max_value=float(top10["aum_mm"].max()),
            ),
        },
    )
