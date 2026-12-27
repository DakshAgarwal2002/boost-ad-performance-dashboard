
import pandas as pd
import streamlit as st
from pathlib import Path

# Get the project directory
BASE_DIR = Path(__file__).resolve().parent

# Excel data folder
DATA_DIR = BASE_DIR / "data"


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
        "Platform",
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

        file_path = DATA_DIR / f"{name}.xlsx"

        # Check whether Excel file exists
        if not file_path.exists():
            raise FileNotFoundError(
                f"Excel file not found: {file_path}. "
                f"Please ensure {name}.xlsx is uploaded "
                f"inside the data folder."
            )

        # Load Excel file
        tables[name] = pd.read_excel(file_path)

    return tables
