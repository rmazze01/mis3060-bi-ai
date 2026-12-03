"""Wildcat Capital Insights: entry point of the multi-page Streamlit app.

Run from the hw08 folder:  streamlit run streamlit_app.py

This file:
1. sets up the page,
2. loads the data ONCE (cached),
3. draws the shared sidebar filters (Year, Client tier, Region),
4. hands the filtered data to the pages and runs the chosen page.
"""

import streamlit as st

from wildcat.data import load_tables, build_monthly, client_snapshots

# Must be the first Streamlit command.
st.set_page_config(
    page_title="Wildcat Capital Insights",
    page_icon=":material/insights:",
    layout="wide",
)


# Read the CSVs and build both tables only once; later runs reuse the result,
# so the pages never re-read the raw files.
@st.cache_data(show_spinner="Loading Wildcat Capital data...")
def get_data():
    tables = load_tables()
    return build_monthly(tables), client_snapshots(tables)


monthly, clients = get_data()

# ---------------------------------------------------------------------------
# Shared sidebar filters. They are drawn here (not inside a page), so they show
# on every page and keep their values when the user switches pages.
# Each one has a key=, which stores its value in st.session_state.
# ---------------------------------------------------------------------------
all_years = sorted(int(y) for y in monthly["year"].unique())
all_tiers = sorted(monthly["client_tier"].unique())
all_regions = sorted(monthly["region"].unique())

st.sidebar.header("Filters")
year = st.sidebar.select_slider("Year", options=all_years, value=all_years[-1], key="year")
tiers = st.sidebar.multiselect("Client tier", all_tiers, default=all_tiers, key="tiers")
regions = st.sidebar.multiselect("Region", all_regions, default=all_regions, key="regions")
st.sidebar.caption("These filters apply to every page.")

# THE ONE PLACE WHERE THE SHARED FILTERS ARE APPLIED.
# Year is NOT applied here: pages need last year too (for YoY and Market Change).
monthly_f = monthly[monthly["client_tier"].isin(tiers) & monthly["region"].isin(regions)]
clients_f = clients[clients["client_tier"].isin(tiers) & clients["region"].isin(regions)]


def describe(chosen, everything):
    """'all' when everything is chosen, 'none' when nothing is, else the list."""
    if len(chosen) == len(everything):
        return "all"
    return ", ".join(chosen) if chosen else "none"


prior = f"compared with {year - 1}" if year - 1 in all_years else "first year: no prior year"
caption = (
    f"Year: {year} ({prior})  |  Client tiers: {describe(tiers, all_tiers)}  |  "
    f"Regions: {describe(regions, all_regions)}"
)

# Everything the pages need, in one place.
st.session_state["wc"] = {
    "year": year,
    "monthly": monthly_f,   # filtered by tier + region, all years
    "clients": clients_f,   # filtered by tier + region, all years
    "caption": caption,
}

# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
pages = [
    st.Page("app_pages/growth_overview.py", title="Growth Overview", icon=":material/trending_up:", default=True),
    st.Page("app_pages/advisor_explorer.py", title="Advisor Explorer", icon=":material/badge:"),
    st.Page("app_pages/client_explorer.py", title="Client Explorer", icon=":material/person_search:"),
    st.Page("app_pages/about.py", title="About", icon=":material/info:"),
]
st.navigation(pages).run()
