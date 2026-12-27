import streamlit as st
from data_loader import load_data
from relationships import build_relationships
from filters import apply_page_filters

from pages.restaurant_team_analysis import (
show_restaurant_kpi_cards,
show_orders_status_donut,
show_payment_method_donut,
show_weekly_gmv_spend_line_restaurant,
show_daily_spend_vs_budget,
show_weekly_orders_clicks_chart,
show_restaurant_alerts
)
from pages.ad_team_analysis import (
    show_attributed_orders_city_donut,
    show_weekly_gmv_spend_line,
    show_kpi_cards,
    show_funnel_stages_chart,
    show_city_performance_matrix,
    show_restaurant_gmv_column_chart
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Tomato Boost Dashboard",
    page_icon="🍅",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --------------------------------------------------
# COMPACT DASHBOARD CSS
# --------------------------------------------------

st.markdown("""
<style>

    .block-container {
        padding-top: 0.45rem;
        padding-bottom: 0rem;
        padding-left: 1rem;
        padding-right: 1rem;
        max-width: 100%;
    }

    h1 {
        font-size: 21px !important;
        margin-bottom: 2px !important;
        padding-bottom: 0px !important;
    }

    h2 {
        font-size: 15px !important;
        margin-top: 2px !important;
        margin-bottom: 2px !important;
    }

    h3 {
        font-size: 13px !important;
        margin-top: 2px !important;
        margin-bottom: 2px !important;
    }

    [data-testid="stMetric"] {
        padding: 4px 7px !important;
        background-color: #F8F9FA;
        border: 1px solid #E5E7EB;
        border-radius: 6px;
    }

    [data-testid="stMetricLabel"] {
        font-size: 10px !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 17px !important;
    }

    [data-testid="stSelectbox"] label {
        font-size: 11px !important;
    }

    [data-testid="stSelectbox"] {
        margin-bottom: 0px !important;
    }

    div[data-testid="stVerticalBlock"] {
        gap: 0.3rem;
    }

    div[data-testid="stElementContainer"] {
        margin-bottom: 0px !important;
    }

    footer {
        visibility: hidden;
    }

    [data-testid="stSidebar"] {
    display: none;
    }

    [data-testid="collapsedControl"] {
    display: none;
    }

    /* Main dashboard heading */
.main-heading {
    font-size: 34px !important;
    font-weight: 800 !important;
    text-align: center;
    margin-top: 5px;
    margin-bottom: 20px;
}

/* Individual page headings */
.page-heading {
    font-size: 28px !important;
    font-weight: 750 !important;
    margin-top: 10px;
    margin-bottom: 18px;
}

/* Hide Streamlit top toolbar */
[data-testid="stHeader"] {
    display: none;
}

/* Hide toolbar and Deploy button */
[data-testid="stToolbar"] {
    display: none;
}

/* Hide decoration bar */
[data-testid="stDecoration"] {
    display: none;
}

/* Remove empty space left by the header */
.block-container {
    padding-top: 0.5rem !important;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

tables = load_data()

# Build relationships
model = build_relationships(tables)


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-heading">🍅 Tomato Boost | Ads Performance Dashboard</div>',
    unsafe_allow_html=True
)
selected_page = st.radio(
    "Select Dashboard",
    ["Ads Team Analysis", "Restaurant Team Analysis"],
    horizontal=True,
    key="dashboard_page"
)

st.divider()

if selected_page == "Ads Team Analysis":
    # --------------------------------------------------
    # ROW 1: FOUR SLICERS
    # --------------------------------------------------

    filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(
        [1, 1, 1, 0.8],
        gap="small"
    )


    # City slicer
    city_options = ["All"] + sorted(
        tables["City"]["City"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    with filter_col1:
        selected_city = st.selectbox(
            "City",
            city_options,
            key="page_city_filter"
        )


    # Platform slicer
    platform_options = ["All"] + sorted(
        tables["dim_platform"]["platform"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    with filter_col2:
        selected_platform = st.selectbox(
            "Platform",
            platform_options,
            key="page_platform_filter"
        )


    # Week slicer
    week_options = ["All"] + (
        tables["Calendar2"]
        .dropna(subset=["Week_Label"])
        .sort_values("Date")["Week_Label"]
        .astype(str)
        .drop_duplicates()
        .tolist()
    )

    with filter_col3:
        selected_week = st.selectbox(
            "Week",
            week_options,
            key="page_week_filter"
        )


    # Top N slicer
    top_n_options = sorted(
        tables["Top N"]["Top N"]
        .dropna()
        .astype(int)
        .unique()
        .tolist()
    )

    with filter_col4:
        selected_top_n = st.selectbox(
            "Top N",
            top_n_options,
            index=top_n_options.index(10)
            if 10 in top_n_options else 0,
            key="page_top_n_filter"
        )


    # --------------------------------------------------
    # APPLY PAGE FILTERS
    # --------------------------------------------------

    filtered_tables = apply_page_filters(
        tables,
        selected_city=selected_city,
        selected_platform=selected_platform,
        selected_week=selected_week,
        selected_top_n=selected_top_n
    )


    # --------------------------------------------------
    # ROW 2: KPI CARDS
    # --------------------------------------------------

    show_kpi_cards(filtered_tables)


    # --------------------------------------------------
    # ROW 3: DONUT CHARTS
    # --------------------------------------------------

    chart_col1, chart_col2 = st.columns(
        [1, 1],
        gap="small"
    )

    with chart_col1:
        show_orders_status_donut(filtered_tables)

    with chart_col2:
        show_attributed_orders_city_donut(filtered_tables)


    # --------------------------------------------------
    # ROW 4: WEEKLY PERFORMANCE + FUNNEL
    # --------------------------------------------------

    chart_col3, chart_col4 = st.columns(
        [1.3, 1],
        gap="small"
    )

    with chart_col3:
        show_weekly_gmv_spend_line(filtered_tables)

    with chart_col4:
        show_funnel_stages_chart(filtered_tables)


    # --------------------------------------------------
    # ROW 5: CITY MATRIX + RESTAURANT GMV
    # --------------------------------------------------

    chart_col5, chart_col6 = st.columns(
        [1, 1.4],
        gap="small"
    )

    with chart_col5:
        show_city_performance_matrix(filtered_tables)

    with chart_col6:
        show_restaurant_gmv_column_chart(
            filtered_tables,
            top_n=selected_top_n
        )

elif selected_page == "Restaurant Team Analysis":
# --------------------------------------------------
    # APPLY PAGE FILTERS
    # --------------------------------------------------

    filtered_tables = apply_page_filters(
        tables,
        # selected_city=selected_city,
        # selected_platform=selected_platform,
        # selected_week=selected_week,
        # selected_top_n=selected_top_n
    )

    st.markdown(
    '<div class="page-heading">Restaurant Team Analysis</div>',
    unsafe_allow_html=True
)
    # Page 2 slicers
    restaurant_options = sorted(
        tables["restaurants"]["restaurant_id"].dropna().unique().tolist()
    )

    platform_options = sorted(
        tables["dim_platform"]["platform"].dropna().unique().tolist()
    )

    week_options = sorted(
        tables["Calendar2"]["Week_Label"].dropna().unique().tolist()
    )

    filter_col1, filter_col2, filter_col3 = st.columns(3)

    with filter_col1:
        selected_restaurant = st.selectbox(
            "Restaurant",
            ["All"] + restaurant_options,
            key="restaurant_page2_filter"
        )

    with filter_col2:
        selected_platform_page2 = st.selectbox(
            "Platform",
            ["All"] + platform_options,
            key="platform_page2_filter"
        )

    with filter_col3:
        selected_week_page2 = st.selectbox(
            "Week",
            ["All"] + week_options,
            key="week_page2_filter"
        )

    # Apply Page 2 slicers independently
    page2_tables = {
        name: df.copy() for name, df in tables.items()
    }

    # Restaurant filter
    if selected_restaurant != "All":
        for name in ["orders", "attributed_orders", "ad_clicks", "ad_spend"]:
            if name in page2_tables and "restaurant_id" in page2_tables[name].columns:
                page2_tables[name] = page2_tables[name][
                    page2_tables[name]["restaurant_id"] == selected_restaurant
                ]

    # Platform filter
    if selected_platform_page2 != "All":
        for name in ["orders", "attributed_orders", "ad_clicks", "ad_spend", "sessions"]:
            if name in page2_tables and "platform" in page2_tables[name].columns:
                page2_tables[name] = page2_tables[name][
                    page2_tables[name]["platform"] == selected_platform_page2
                ]

    # Week filter
    if selected_week_page2 != "All":
        for name, date_column in [
            ("orders", "Order_Date"),
            ("attributed_orders", "Order_Date"),
            ("ad_clicks", "Click_Date"),
            ("ad_spend", "Click_Date"),
            ("sessions", "Date")
        ]:
            if name in page2_tables and date_column in page2_tables[name].columns:
                page2_tables[name] = page2_tables[name].merge(
                    tables["Calendar2"][["Date", "Week_Label"]],
                    left_on=date_column,
                    right_on="Date",
                    how="inner"
                )
                page2_tables[name] = page2_tables[name][
                    page2_tables[name]["Week_Label"] == selected_week_page2
                ].drop(columns=["Date_y", "Week_Label"], errors="ignore")
    # KPI CARDS
    with st.container(border=True):
        st.markdown("**Restaurant Performance Overview**")
        show_restaurant_kpi_cards(page2_tables)

    st.divider()

    # VISUAL ROW 1
    chart_col1, chart_col2 = st.columns(2, gap="small")

    with chart_col1:
        with st.container(border=True):
            show_orders_status_donut(page2_tables)

    with chart_col2:
        with st.container(border=True):
            show_payment_method_donut(page2_tables)

    # VISUAL ROW 2
    chart_col3, chart_col4 = st.columns(2, gap="small")

    with chart_col3:
        with st.container(border=True):
            show_weekly_gmv_spend_line_restaurant(page2_tables)

    with chart_col4:
        with st.container(border=True):
            show_daily_spend_vs_budget(page2_tables)

    # VISUAL ROW 3
    chart_col5, chart_col6 = st.columns(2, gap="small")

    with chart_col5:
        with st.container(border=True):
            show_weekly_orders_clicks_chart(page2_tables)

    with st.container(border=True):
        show_restaurant_alerts(page2_tables)