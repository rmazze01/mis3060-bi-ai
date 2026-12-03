"""KPI functions for the Wildcat Capital app. No Streamlit code in this file.

Each KPI function takes an already-filtered monthly table (from
wildcat.data.build_monthly) and returns one number. They mirror the
Assignment 6 measures behind the Assignment 7 Power BI report.

Business rules:
- AUM, clients and alpha are balances: taken from the last month with AUM,
  never summed across months.
- Fees and net flows are flows: summed over the selection.
- Rates are recomputed from sums, never averaged.
- A year with no prior year (2020) gets NaN ("no prior year"), not 0.
"""

import math

NAN = float("nan")

# Alpha Signal thresholds (same as Assignment 6/7 DAX):
#   weighted alpha >= +2.0%  -> "Outperforming"
#   weighted alpha <= -2.0%  -> "Lagging"
#   otherwise                -> "In line"
OUTPERFORM_AT = 0.02
LAG_AT = -0.02

# Advisor fee-rate gap flag: an advisor's effective fee rate this many bps
# (or more) above / below the firm's rate is flagged.
GAP_FLAG_BPS = 2


def _last_month_rows(df):
    """Rows of df in the last month that has AUM above 0 (empty if there is none)."""
    with_aum = df[df["ending_aum"] > 0]
    if with_aum.empty:
        return df.iloc[0:0]
    return df[df["month"] == with_aum["month"].max()]


def _divide(top, bottom):
    """top / bottom, or NaN when bottom is 0 or missing."""
    if bottom == 0 or _is_missing(bottom) or _is_missing(top):
        return NAN
    return top / bottom


def _is_missing(x):
    """True if x is None or NaN."""
    return x is None or (isinstance(x, float) and math.isnan(x))


# ---------------------------------------------------------------------------
# From ICE 13
# ---------------------------------------------------------------------------

def ending_aum(df):
    """AUM summed within the last month that has AUM (a balance, never summed across months); 0 if none."""
    return _last_month_rows(df)["ending_aum"].sum()


def total_fees(df):
    """Total fee dollars: sum of fees over all months in df."""
    return df["fees"].sum()


def net_flows(df):
    """Net flows: sum of Deposits minus Withdrawals over all months in df."""
    return df["net_flows"].sum()


def effective_fee_rate_bps(df):
    """Annualized fee rate in bps: sum of fees x 12 x 10,000 / sum of fee basis (NaN if no basis)."""
    return _divide(df["fees"].sum() * 12 * 10_000, df["fee_basis"].sum())


# ---------------------------------------------------------------------------
# New in HW8
# ---------------------------------------------------------------------------

def ending_clients(df):
    """Number of clients with AUM in the last month of df (a balance)."""
    return int(_last_month_rows(df)["clients"].sum())


def avg_aum_per_client(df):
    """Ending AUM / Ending Clients (NaN if there are no clients)."""
    return _divide(ending_aum(df), ending_clients(df))


def fee_yield_bps(df):
    """Fee yield in bps: sum of fees x 12 x 10,000 / sum of monthly AUM (NaN if no AUM)."""
    return _divide(df["fees"].sum() * 12 * 10_000, df["ending_aum"].sum())


def growth_split(df, year):
    """Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change = (AUM - AUM LY) - Net Flows, Organic Growth = Net Flows / AUM LY.

    df: the monthly table with tier/region filters applied but ALL years kept,
    so last year's ending AUM can be found. Values needing last year are NaN
    when there is no prior year (e.g. 2020).
    """
    this_year = df[df["year"] == year]
    last_year = df[df["year"] == year - 1]

    aum = ending_aum(this_year)
    aum_ly = ending_aum(last_year) if not last_year.empty else NAN
    if aum_ly == 0:
        aum_ly = NAN  # no AUM last year -> no prior year to compare
    flows = net_flows(this_year)

    if _is_missing(aum_ly):
        market_change = NAN
    else:
        market_change = (aum - aum_ly) - flows

    return {
        "ending_aum": aum,
        "ending_aum_ly": aum_ly,
        "aum_yoy_pct": _divide(aum - aum_ly, aum_ly),
        "net_flows": flows,
        "market_change": market_change,
        "organic_growth_rate": _divide(flows, aum_ly),
    }


def weighted_alpha(df):
    """AUM-weighted alpha at the last month: alpha_num / alpha_den, suspect returns excluded (NaN if none)."""
    last = _last_month_rows(df)
    return _divide(last["alpha_num"].sum(), last["alpha_den"].sum())


def alpha_signal(alpha):
    """'Outperforming' if alpha >= +2.0%, 'Lagging' if <= -2.0%, else 'In line'; '' if alpha is missing."""
    if _is_missing(alpha):
        return ""
    if alpha >= OUTPERFORM_AT:
        return "Outperforming"
    if alpha <= LAG_AT:
        return "Lagging"
    return "In line"


def fee_rate_gap_flag(gap_bps):
    """'Below firm' if the fee-rate gap is <= -2 bps, 'Above firm' if >= +2 bps, else 'In line'; 'n/a' if missing."""
    if _is_missing(gap_bps):
        return "n/a"
    if gap_bps <= -GAP_FLAG_BPS:
        return "Below firm"
    if gap_bps >= GAP_FLAG_BPS:
        return "Above firm"
    return "In line"


# ---------------------------------------------------------------------------
# Number formatting (used by the pages)
# ---------------------------------------------------------------------------

def money(x):
    """Dollar text like $12.73B, $48.7M, $512K or -$1.2M (sign first); 'n/a' for missing values."""
    if _is_missing(x):
        return "n/a"
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e9:
        return f"{sign}${x / 1e9:.2f}B"
    if x >= 1e6:
        return f"{sign}${x / 1e6:.1f}M"
    return f"{sign}${x / 1e3:.0f}K"


def pct(x, decimals=1):
    """Percent text like 19.6% or -7.0%; 'n/a' for missing values."""
    if _is_missing(x):
        return "n/a"
    return f"{x:.{decimals}%}"
