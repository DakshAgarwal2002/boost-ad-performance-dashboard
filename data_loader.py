import pandas as pd
import streamlit as st

@st.cache_data
def load_data():
    tables = {}

    files = [
        "Ad Performance Measures",
        "ad_spend",
        "attributed_orders",
        "Budget Week",
        "calendar",
        "Calendar2",
        "dim_platform",
        "Funnel Stages",
        "platform",
        "sessions",
        "Top N",
        "orders",
        "ad_clicks",
        "ad_impressions",
        "campaigns",
        "restaurants",
        "City"
    ]

    for name in files:
        tables[name] = pd.read_excel(
            f"data/{name}.xlsx"
        )

    return tables