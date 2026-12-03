"""Client Explorer: filter clients, download the list, and look at one client's
return against its benchmark.
"""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat import metrics as m

ACCENT = "#118DFF"
GREY = "#8C8C8C"

ctx = st.session_state["wc"]
year = ctx["year"]
cl = ctx["clients"]                                   # tier + region filtered, all years
cy = cl[(cl["year"] == year) & (cl["aum"] > 0)]       # selected year, months with a balance

st.title("Client Explorer")
st.caption(ctx["caption"])

if cy.empty:
    st.warning("No data for this selection. Please choose at least one client tier and one region in the sidebar.")
    st.stop()

# One row per client at the LAST MONTH OF THE YEAR (AUM is a balance).
# Clients who left before year-end have no balance then, so they are not listed
# (same rule as Ending AUM on the other pages).
year_end = cy["month"].max()
latest = cy[cy["month"] == year_end].copy()
left_during_year = cy["client_id"].nunique() - latest["client_id"].nunique()
suspect_in_year = cy.groupby("client_id")["is_return_suspect"].max().astype(bool)
latest["suspect"] = latest["client_id"].map(suspect_in_year)
latest["aum_mm"] = latest["aum"] / 1e6

# ---------------------------------------------------------------------------
# Page-only filters
# ---------------------------------------------------------------------------
f1, f2, f3 = st.columns([2, 2, 1])
risks = sorted(latest["risk_profile"].unique())
risk_sel = f1.multiselect("Risk profile", risks, default=risks, key="ce_risk")

top_mm = float(math.ceil(latest["aum_mm"].max()))
# If remembered values no longer fit (shared filters changed), start over.
saved_range = st.session_state.get("ce_aum")
if saved_range is not None and (saved_range[0] < 0 or saved_range[1] > top_mm):
    st.session_state.pop("ce_aum", None)
aum_range = f2.slider("Ending AUM ($M)", min_value=0.0, max_value=top_mm, value=(0.0, top_mm),
                      step=0.1, format="$%.1fM", key="ce_aum")
exclude = f3.checkbox("Exclude suspect returns", value=True, key="ce_exclude",
                      help="Drops clients with any return flagged as suspect in the selected year.")

shown = latest[
    latest["risk_profile"].isin(risk_sel)
    & latest["aum_mm"].between(aum_range[0], aum_range[1])
]
if exclude:
    shown = shown[~shown["suspect"]]

if shown.empty:
    st.warning("No clients match these filters. Widen the AUM range or choose more risk profiles.")
    st.stop()

shown = shown.sort_values("aum", ascending=False)

# ---------------------------------------------------------------------------
# Client list + download
# ---------------------------------------------------------------------------
st.subheader(f"{len(shown):,} clients match, holding {m.money(shown['aum'].sum())} at the end of {year}")
if left_during_year:
    st.caption(f"{left_during_year:,} clients left during {year} and have no year-end balance, so they are not listed.")
table = shown[[
    "client_id", "client", "client_tier", "risk_profile", "advisor", "region", "benchmark",
    "aum_mm", "return_ytd", "benchmark_return_ytd", "active_alpha_ytd", "suspect",
]].copy()
for col in ["return_ytd", "benchmark_return_ytd", "active_alpha_ytd"]:
    table[col] = table[col] * 100  # show as percent
st.dataframe(
    table,
    hide_index=True,
    width="stretch",
    height=360,
    column_config={
        "client_id": st.column_config.NumberColumn("ID", format="%d"),
        "client": st.column_config.TextColumn("Client"),
        "client_tier": st.column_config.TextColumn("Tier"),
        "risk_profile": st.column_config.TextColumn("Risk profile"),
        "advisor": st.column_config.TextColumn("Advisor"),
        "region": st.column_config.TextColumn("Region"),
        "benchmark": st.column_config.TextColumn("Benchmark"),
        "aum_mm": st.column_config.NumberColumn("Ending AUM", format="$%.2fM"),
        "return_ytd": st.column_config.NumberColumn("Return YTD", format="%.1f%%"),
        "benchmark_return_ytd": st.column_config.NumberColumn("Benchmark YTD", format="%.1f%%"),
        "active_alpha_ytd": st.column_config.NumberColumn("Alpha YTD", format="%+.1f%%"),
        "suspect": st.column_config.CheckboxColumn("Suspect return"),
    },
)
st.download_button(
    "Download client list as CSV",
    data=shown.drop(columns="aum_mm").to_csv(index=False).encode("utf-8"),
    file_name=f"wildcat_clients_{year}.csv",
    mime="text/csv",
)

# ---------------------------------------------------------------------------
# One client: return vs benchmark through the year
# ---------------------------------------------------------------------------
st.divider()
names = dict(zip(shown["client_id"], shown["client"]))
options = list(names)  # largest client first
if st.session_state.get("ce_client") not in options:
    st.session_state.pop("ce_client", None)
client_id = st.selectbox(
    "Choose a client", options, key="ce_client",
    format_func=lambda cid: f"{names[cid]} (#{cid})",
)

hist = cy[cy["client_id"] == client_id].sort_values("month")
last = hist.iloc[-1]
alpha = last["return_ytd"] - last["benchmark_return_ytd"]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Ending AUM", m.money(last["aum"]))
k2.metric("Return YTD", m.pct(last["return_ytd"]))
k3.metric(f"Benchmark YTD ({last['benchmark']})", m.pct(last["benchmark_return_ytd"]))
k4.metric("Return minus benchmark", f"{alpha * 100:+.1f} pts")

verb = "beat" if alpha >= 0 else "trailed"
title = f"{last['client']} {verb} the {last['benchmark']} by {abs(alpha) * 100:.1f} pts in {year} (year to date)"
fig = go.Figure()
fig.add_scatter(x=hist["month"], y=hist["return_ytd"], name="Client return YTD", mode="lines+markers",
                line=dict(color=ACCENT, width=3), hovertemplate="%{x|%b %Y}: %{y:.1%}<extra></extra>")
fig.add_scatter(x=hist["month"], y=hist["benchmark_return_ytd"], name=f"{last['benchmark']} YTD",
                mode="lines", line=dict(color=GREY, width=2, dash="dash"),
                hovertemplate="%{x|%b %Y}: %{y:.1%}<extra></extra>")
fig.update_yaxes(tickformat=".0%", zeroline=True, zerolinecolor="#999")
fig.update_xaxes(dtick="M1", tickformat="%b")
fig.update_layout(title=dict(text=title, font=dict(size=16)), height=380,
                  margin=dict(l=10, r=10, t=60, b=10), plot_bgcolor="rgba(0,0,0,0)",
                  legend=dict(orientation="h", y=-0.15))
st.plotly_chart(fig, width="stretch")

bad_months = hist.loc[hist["is_return_suspect"] == 1, "month"]
if not bad_months.empty:
    st.caption("⚠ Suspect return in: " + ", ".join(f"{d:%b %Y}" for d in bad_months)
               + ". Treat this client's return with care.")
