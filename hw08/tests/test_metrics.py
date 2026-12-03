"""Tests for wildcat/metrics.py against my Assignment 6 verified values.

Run from the hw08 folder:  pytest -q

Expected values come from:
- hw06/reports/measure_reconciliation.csv (Power BI = pandas, Assignment 6)
- hw06/powerbi/measures.md (Total Fees $48,714,005.93 and Effective Fee Rate 45.53 bps for 2024)
- hw07/reports/kpi_reconciliation.csv (growth split by tier and region, Assignment 7)
"""

import math

import pytest

from wildcat import metrics as m
from wildcat.data import build_monthly, load_tables


@pytest.fixture(scope="module")
def monthly():
    """The 4,500-row monthly table, built once for all tests in this file."""
    return build_monthly(load_tables())


@pytest.fixture(scope="module")
def y2024(monthly):
    """Firm-level 2024 rows (all tiers, all regions)."""
    return monthly[monthly["year"] == 2024]


# ---------------------------------------------------------------------------
# 1. Firm-level 2024 KPIs (ICE 13 Checkpoint 2b: $12.73B, $48.7M, $77.5M, 45.5 bps)
# ---------------------------------------------------------------------------

def test_monthly_table_shape(monthly):
    assert len(monthly) == 4_500
    assert not monthly.duplicated(["month", "client_tier", "advisor_id"]).any()


def test_firm_2024_kpis(y2024):
    assert m.ending_aum(y2024) == pytest.approx(12_729_572_078.86, abs=0.01)
    assert m.total_fees(y2024) == pytest.approx(48_714_005.93, abs=0.01)
    assert m.net_flows(y2024) == pytest.approx(77_513_055.26, abs=0.01)
    assert m.effective_fee_rate_bps(y2024) == pytest.approx(45.53, abs=0.005)


def test_firm_2024_clients_yield_alpha(y2024):
    assert m.ending_clients(y2024) == 2_325
    assert m.fee_yield_bps(y2024) == pytest.approx(43.154344, abs=1e-6)
    assert m.weighted_alpha(y2024) == pytest.approx(0.014480, abs=1e-6)
    assert m.alpha_signal(m.weighted_alpha(y2024)) == "In line"


# ---------------------------------------------------------------------------
# 2. 2024 growth split
# ---------------------------------------------------------------------------

def test_growth_split_2024(monthly):
    g = m.growth_split(monthly, 2024)
    assert g["ending_aum_ly"] == pytest.approx(10_644_971_737.00, abs=0.01)
    assert g["aum_yoy_pct"] == pytest.approx(0.195830, abs=1e-6)
    assert g["market_change"] == pytest.approx(2_007_087_286.60, abs=0.01)
    assert g["organic_growth_rate"] == pytest.approx(0.007282, abs=1e-6)
    # The parts add up: AUM change = net flows + market change
    assert g["net_flows"] + g["market_change"] == pytest.approx(g["ending_aum"] - g["ending_aum_ly"])


# ---------------------------------------------------------------------------
# 3. Segments: one client tier and one region
# ---------------------------------------------------------------------------

def test_segment_retail_2024(monthly):
    retail = monthly[monthly["client_tier"] == "Retail"]
    r24 = retail[retail["year"] == 2024]
    assert m.ending_aum(r24) == pytest.approx(533_452_497.89, abs=0.01)
    assert m.ending_clients(r24) == 1_394
    assert m.fee_yield_bps(r24) == pytest.approx(82.810536, abs=1e-6)
    assert m.weighted_alpha(r24) == pytest.approx(0.024041, abs=1e-6)
    assert m.alpha_signal(m.weighted_alpha(r24)) == "Outperforming"
    g = m.growth_split(retail, 2024)
    assert g["net_flows"] == pytest.approx(44_184_047.61, abs=0.01)
    assert g["market_change"] == pytest.approx(41_472_801.61, abs=0.01)
    assert g["organic_growth_rate"] == pytest.approx(0.098670, abs=1e-6)


def test_segment_northeast_2024(monthly):
    ne = monthly[monthly["region"] == "Northeast"]
    g = m.growth_split(ne, 2024)
    assert g["ending_aum"] == pytest.approx(4_530_738_631.38, abs=0.01)
    assert g["net_flows"] == pytest.approx(32_200_393.44, abs=0.01)
    assert g["market_change"] == pytest.approx(703_081_496.10, abs=0.01)


# ---------------------------------------------------------------------------
# 4. Trap test: Ending AUM is a balance, NOT the sum of monthly AUM
# ---------------------------------------------------------------------------

def test_trap_ending_aum_is_not_sum_of_months(monthly, y2024):
    naive_2024 = y2024["ending_aum"].sum()  # adds 12 month-end balances together
    assert naive_2024 > 10 * m.ending_aum(y2024)  # roughly 12x too big
    assert m.ending_aum(y2024) != pytest.approx(naive_2024)
    # Assignment 6 "AUM (naive SUM)" over all years: the number we must never show
    assert monthly["ending_aum"].sum() == pytest.approx(566_681_084_542.48, abs=0.01)
    assert m.ending_aum(monthly) == pytest.approx(12_729_572_078.86, abs=0.01)


# ---------------------------------------------------------------------------
# 5. First year: 2020 has no prior year (NaN, not 0)
# ---------------------------------------------------------------------------

def test_first_year_has_no_prior_year(monthly):
    g = m.growth_split(monthly, 2020)
    assert g["ending_aum"] == pytest.approx(8_130_190_789.37, abs=0.01)
    for key in ["ending_aum_ly", "aum_yoy_pct", "market_change", "organic_growth_rate"]:
        assert math.isnan(g[key]), f"{key} should be NaN (no prior year), got {g[key]}"
    assert m.money(g["market_change"]) == "n/a"


# ---------------------------------------------------------------------------
# 6. Suspect returns are excluded from weighted alpha
# ---------------------------------------------------------------------------

def test_weighted_alpha_excludes_suspect_returns(monthly):
    dec = monthly[monthly["month"] == monthly["month"].max()]
    # alpha_den counts only clean snapshots, so it is smaller than total AUM
    assert dec["alpha_den"].sum() < dec["ending_aum"].sum()
    assert m.weighted_alpha(monthly[monthly["year"] == 2022]) == pytest.approx(0.028494, abs=1e-6)


# ---------------------------------------------------------------------------
# 7. Labels and formatting
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("alpha, label", [
    (0.02, "Outperforming"), (0.0199, "In line"), (-0.0199, "In line"),
    (-0.02, "Lagging"), (float("nan"), ""),
])
def test_alpha_signal_thresholds(alpha, label):
    assert m.alpha_signal(alpha) == label


@pytest.mark.parametrize("value, text", [
    (12_729_572_078.86, "$12.73B"), (77_513_055.26, "$77.5M"), (512_000, "$512K"),
    (-1_234_567, "-$1.2M"), (-777_700_000, "-$777.7M"), (float("nan"), "n/a"), (None, "n/a"),
])
def test_money_format(value, text):
    assert m.money(value) == text
