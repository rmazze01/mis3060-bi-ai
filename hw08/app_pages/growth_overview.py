"""Growth Overview: rebuilds the Assignment 7 Power BI page
"Where did AUM growth come from: markets or new money?"
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat import metrics as m

ACCENT = "#118DFF"  # the one accent color: net flows (new money)
GREY = "#B8B8B8"    # market change and other context
DARK = "#404040"    # totals

ctx = st.session_state["wc"]
year = ctx["year"]
df = ctx["monthly"]                 # tier + region filtered, all years
df_year = df[df["year"] == year]    # the selected year

st.title("Where did AUM growth come from: markets or new money?")
st.caption(ctx["caption"])

if df_year.empty:
    st.warning("No data for this selection. Please choose at least one client tier and one region in the sidebar.")
    st.stop()


def style(fig, title, height=380):
    """Same look for every chart: insight title, no background, small margins."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16)),
        height=height,
        margin=dict(l=10, r=10, t=60, b=10),
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", y=-0.15),
    )
    return fig


# ---------------------------------------------------------------------------
# KPI cards
# ---------------------------------------------------------------------------
g = m.growth_split(df, year)
has_prev = not pd.isna(g["ending_aum_ly"])

c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Ending AUM",
    m.money(g["ending_aum"]),
    delta=f"{g['aum_yoy_pct']:+.1%} YoY" if has_prev else None,
    help="AUM in the last month of the year (a balance, never summed across months). Delta: change vs last year's ending AUM.",
)
c2.metric("Net Flows", m.money(g["net_flows"]), help="Deposits − Withdrawals, summed over the year.")
c3.metric("Market Change", m.money(g["market_change"]), help="(Ending AUM − Ending AUM last year) − Net Flows.")
c4.metric("Organic Growth Rate", m.pct(g["organic_growth_rate"], 2), help="Net Flows ÷ Ending AUM last year.")

if not has_prev:
    st.info(
        f"{year} is the first year in the data, so there is no prior year: Market Change, Organic Growth "
        "and the growth split need last year's ending AUM. Choose a later year to see them."
    )
else:
    # -----------------------------------------------------------------------
    # Flows vs market: waterfall-style chart (net flows -> market change -> total)
    # -----------------------------------------------------------------------
    flows = g["net_flows"]
    market = g["market_change"]
    total = flows + market  # = Ending AUM - Ending AUM last year

    if total > 0:
        title = (
            f"Market change drove {market / total:.1%} of {year} AUM growth; "
            f"net new money drove {flows / total:.1%}"
        )
    else:
        title = (
            f"AUM fell {m.money(-total)} in {year}: market change of {m.money(market)} "
            f"outweighed net flows of {m.money(flows)}"
        )

    fig = go.Figure(
        go.Bar(
            x=["Net flows", "Market change", f"Total change in {year}"],
            y=[flows, market, total],
            base=[0, flows, 0],  # market change starts where net flows end
            marker_color=[ACCENT, GREY, DARK],
            text=[m.money(flows), m.money(market), m.money(total)],
            textposition="outside",
            hovertemplate="%{x}: %{text}<extra></extra>",
        )
    )
    fig.update_yaxes(tickprefix="$", exponentformat="B", zeroline=True, zerolinecolor="#999")
    st.plotly_chart(style(fig, title), width="stretch")
    st.caption(
        "Market Change = (Ending AUM − Ending AUM last year) − Net Flows: the part of the year's AUM change "
        "not explained by net flows. It includes investment performance, fees and other cash effects, and is "
        "not a measured market return. In 2021–2023 it also includes balances of clients who joined or left."
    )

    # -----------------------------------------------------------------------
    # The same split by client tier and by region
    # -----------------------------------------------------------------------
    def split_by(column):
        """Net flows and market change for each value of column (tier or region)."""
        rows = []
        for value in sorted(df[column].unique()):
            s = m.growth_split(df[df[column] == value], year)
            rows.append({column: value, "net_flows": s["net_flows"], "market_change": s["market_change"]})
        out = pd.DataFrame(rows).dropna()
        out["growth"] = out["net_flows"] + out["market_change"]
        return out

    left, right = st.columns(2)

    # By client tier: share of each tier's growth that came from new money.
    tiers = split_by("client_tier")
    all_positive = (tiers[["net_flows", "market_change"]] >= 0).all().all() and (tiers["growth"] > 0).all()
    fig_t = go.Figure()
    if all_positive and total > 0:
        tiers["flow_share"] = tiers["net_flows"] / tiers["growth"]
        tiers["market_share"] = tiers["market_change"] / tiers["growth"]
        tiers = tiers.sort_values("flow_share")  # largest share ends up on top
        top = tiers.iloc[-1]
        if len(tiers) > 1:
            title_t = (
                f"{top['client_tier']} relied most on new money: {top['flow_share']:.1%} of its "
                f"{year} growth, vs {flows / total:.1%} overall"
            )
        else:
            title_t = f"New money drove {top['flow_share']:.1%} of {top['client_tier']}'s {year} growth"
        fig_t.add_bar(y=tiers["client_tier"], x=tiers["flow_share"], name="Net flows", orientation="h",
                      marker_color=ACCENT, customdata=tiers["net_flows"].map(m.money),
                      hovertemplate="%{y} net flows: %{customdata} (%{x:.1%})<extra></extra>")
        fig_t.add_bar(y=tiers["client_tier"], x=tiers["market_share"], name="Market change", orientation="h",
                      marker_color=GREY, customdata=tiers["market_change"].map(m.money),
                      hovertemplate="%{y} market change: %{customdata} (%{x:.1%})<extra></extra>")
        fig_t.update_layout(barmode="stack")
        fig_t.update_xaxes(tickformat=".0%", range=[0, 1])
    else:
        # A 100% bar only makes sense when every part is positive; otherwise show dollars.
        tiers = tiers.sort_values("growth")
        title_t = f"{year} AUM change by client tier: net flows vs market change"
        fig_t.add_bar(y=tiers["client_tier"], x=tiers["net_flows"], name="Net flows", orientation="h", marker_color=ACCENT)
        fig_t.add_bar(y=tiers["client_tier"], x=tiers["market_change"], name="Market change", orientation="h", marker_color=GREY)
        fig_t.update_layout(barmode="relative")
        fig_t.update_xaxes(tickprefix="$", exponentformat="B")
    left.plotly_chart(style(fig_t, title_t), width="stretch")

    # By region: dollars, sorted largest growth on top.
    regions = split_by("region").sort_values("growth")
    region_total = regions["growth"].sum()
    if len(regions) == 1:
        verb = "grew" if region_total >= 0 else "fell"
        title_r = f"{regions.iloc[0]['region']}'s AUM {verb} by {m.money(abs(region_total))} in {year}"
    elif (regions["growth"] > 0).all():  # a share of growth only makes sense when every region grew
        top = regions.iloc[-1]
        title_r = (
            f"{top['region']} produced {top['growth'] / region_total:.1%} of {year} AUM growth "
            f"({m.money(top['growth'])})"
        )
    else:
        title_r = f"{year} AUM change by region: net flows vs market change"
    fig_r = go.Figure()
    fig_r.add_bar(y=regions["region"], x=regions["net_flows"], name="Net flows", orientation="h",
                  marker_color=ACCENT, customdata=regions["net_flows"].map(m.money),
                  hovertemplate="%{y} net flows: %{customdata}<extra></extra>")
    fig_r.add_bar(y=regions["region"], x=regions["market_change"], name="Market change", orientation="h",
                  marker_color=GREY, customdata=regions["market_change"].map(m.money),
                  hovertemplate="%{y} market change: %{customdata}<extra></extra>")
    fig_r.update_layout(barmode="relative")
    fig_r.update_xaxes(tickprefix="$", exponentformat="B", zeroline=True, zerolinecolor="#999")
    right.plotly_chart(style(fig_r, title_r), width="stretch")

# ---------------------------------------------------------------------------
# AUM trend (all years, selected year shaded)
# ---------------------------------------------------------------------------
trend = df.groupby("month", as_index=False)["ending_aum"].sum()  # AUM per month (summed within a month only)
if has_prev:
    word = "grew" if g["aum_yoy_pct"] >= 0 else "fell"
    title_a = f"AUM {word} {abs(g['aum_yoy_pct']):.1%} in {year}, ending the year at {m.money(g['ending_aum'])}"
else:
    title_a = f"AUM ended {year} at {m.money(g['ending_aum'])}"
fig_a = go.Figure(
    go.Scatter(
        x=trend["month"], y=trend["ending_aum"], mode="lines", line=dict(color=ACCENT, width=3),
        customdata=trend["ending_aum"].map(m.money),
        hovertemplate="%{x|%b %Y}: %{customdata}<extra></extra>",
    )
)
fig_a.add_vrect(x0=f"{year}-01-01", x1=f"{year}-12-31", fillcolor=GREY, opacity=0.2, line_width=0)
fig_a.update_yaxes(tickprefix="$", exponentformat="B", rangemode="tozero")
st.plotly_chart(style(fig_a, title_a, height=340), width="stretch")
st.caption("Monthly AUM for the selected tiers and regions; the shaded band is the selected year.")
