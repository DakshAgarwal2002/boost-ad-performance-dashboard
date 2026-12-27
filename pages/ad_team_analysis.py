import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

def show_kpi_cards(tables):
    st.subheader("Key Performance Indicators")

    ad_clicks = tables["ad_clicks"]
    orders = tables["orders"]
    ad_spend = tables["ad_spend"]
    attributed_orders = tables["attributed_orders"]
    campaigns = tables["campaigns"]

    total_spend = ad_clicks["cost_inr"].sum()

    delivered = orders[
        orders["status"].astype(str).str.lower() == "delivered"
    ]

    delivered_gmv = (
        delivered["items_value_inr"].sum()
        + delivered["delivery_fee_inr"].sum()
        - delivered["discount_inr"].sum()
    )

    total_ad_spend = ad_spend["ad_spend"].sum()
    attributed_gmv = attributed_orders["net_gmv"].sum()
    roas = attributed_gmv / total_ad_spend if total_ad_spend else 0

    kpis = [
        ("Actual Ad Spend", f"₹{total_spend:,.0f}"),
        ("Delivered GMV", f"₹{delivered_gmv:,.0f}"),
        ("ROAS", f"{roas:.2f}x"),
        ("Attributed Orders", f"{attributed_orders['order_id'].count():,}"),
        ("Total Clicks", f"{ad_clicks['click_id'].count():,}"),
        ("Campaign Restaurants", f"{campaigns['restaurant_id'].count():,}")
    ]

    # Three columns per row for larger cards
    for row_start in range(0, 6, 3):
        cols = st.columns(3, gap="large")

        for col, (label, value) in zip(
            cols, kpis[row_start:row_start + 3]
        ):
            with col:
                st.markdown(
                    f"""
                    <div style="
                        background-color: #F8F9FA;
                        border: 1px solid #E5E7EB;
                        border-radius: 10px;
                        padding: 14px 18px;
                        min-height: 95px;
                        margin-bottom: 10px;
                    ">
                        <div style="
                            font-size: 13px;
                            color: #555;
                            font-weight: 500;
                            margin-bottom: 8px;
                        ">{label}</div>
                        <div style="
                            font-size: 22px;
                            color: #222;
                            font-weight: 600;
                            white-space: nowrap;
                        ">{value}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

def show_attributed_orders_city_donut(tables):

    st.subheader("Attributed Orders by City")

    orders = tables["attributed_orders"].copy()

    # Use the City dimension column
    city_col = "CITY" if "CITY" in orders.columns else "city"

    # Aggregate count of order IDs by city
    city_data = (
        orders.groupby(city_col, dropna=False)["order_id"]
        .count()
        .reset_index(name="Attributed Orders")
    )

    city_data[city_col] = (
        city_data[city_col].fillna("Unknown").astype(str)
    )

    fig = px.pie(
        city_data,
        names=city_col,
        values="Attributed Orders",
        hole=0.55,
        title="Attributed Orders by City"
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+value",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Attributed Orders: %{value:,}<br>"
            "Share: %{percent}<extra></extra>"
        )
    )

    fig.update_layout(
        height=380,
        legend_title_text="City",
        margin=dict(t=50, b=20, l=20, r=20)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="attributed_orders_city_donut"
    )


def show_weekly_gmv_spend_line(tables):

    st.subheader("Weekly Attributed GMV vs Ad Spend")

    calendar = tables["Calendar2"].copy()
    attributed = tables["attributed_orders"].copy()
    spend = tables["ad_spend"].copy()

    # Normalize dates
    calendar["Date"] = pd.to_datetime(calendar["Date"]).dt.normalize()
    attributed["Order_Date"] = pd.to_datetime(
        attributed["Order_Date"]
    ).dt.normalize()
    spend["click_date"] = pd.to_datetime(
        spend["click_date"]
    ).dt.normalize()

    # Keep required calendar columns
    calendar = calendar[
        ["Date", "Week_Label", "Week_Date_Range"]
    ].drop_duplicates(subset=["Date"])

    # Map attributed orders to Calendar2
    attributed = attributed.merge(
        calendar,
        left_on="Order_Date",
        right_on="Date",
        how="left"
    )

    # Map ad spend to Calendar2 using click date
    spend = spend.merge(
        calendar,
        left_on="click_date",
        right_on="Date",
        how="left"
    )

    # Weekly attributed GMV
    weekly_gmv = (
        attributed.groupby("Week_Label", dropna=False)
        .agg(
            Attributed_GMV=("net_gmv", "sum"),
            Week_Date_Range=("Week_Date_Range", "first")
        )
        .reset_index()
    )

    # Weekly total ad spend
    weekly_spend = (
        spend.groupby("Week_Label", dropna=False)
        .agg(
            Total_Ad_Spend=("ad_spend", "sum")
        )
        .reset_index()
    )

    # Combine weekly values
    weekly = weekly_gmv.merge(
        weekly_spend,
        on="Week_Label",
        how="outer"
    )

    weekly["Attributed_GMV"] = weekly["Attributed_GMV"].fillna(0)
    weekly["Total_Ad_Spend"] = weekly["Total_Ad_Spend"].fillna(0)

    # Calculate weekly ROAS
    weekly["ROAS"] = np.where(
        weekly["Total_Ad_Spend"] != 0,
        weekly["Attributed_GMV"] / weekly["Total_Ad_Spend"],
        0
    )

    # Sort weeks chronologically using Calendar2
    week_order = (
        calendar[["Week_Label", "Date"]]
        .drop_duplicates()
        .groupby("Week_Label")["Date"]
        .min()
        .sort_values()
        .index
        .tolist()
    )

    weekly["Week_Label"] = pd.Categorical(
        weekly["Week_Label"],
        categories=week_order,
        ordered=True
    )

    weekly = weekly.sort_values("Week_Label")

    # Create line chart
    fig = px.line(
        weekly,
        x="Week_Label",
        y=["Attributed_GMV", "Total_Ad_Spend"],
        markers=True,
        custom_data=["ROAS", "Week_Date_Range"],
        labels={
            "Week_Label": "Week",
            "value": "Amount (INR)",
            "variable": "Measure",
            "Attributed_GMV": "Attributed GMV",
            "Total_Ad_Spend": "Total Ad Spend"
        },
        title="Weekly Attributed GMV vs Total Ad Spend"
    )

    fig.update_traces(
        hovertemplate=(
            "<b>Week: %{x}</b><br>"
            "Value: ₹%{y:,.2f}<br>"
            "ROAS: %{customdata[0]:.2f}x<br>"
            "Date Range: %{customdata[1]}"
            "<extra>%{fullData.name}</extra>"
        )
    )

    fig.update_layout(
        height=450,
        hovermode="x unified",
        xaxis_title="Week",
        yaxis_title="Amount (₹)",
        legend_title="Measures",
        margin=dict(t=60, b=30, l=30, r=30)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="weekly_gmv_spend_line"
    )

def show_funnel_stages_chart(tables):
    st.subheader("Advertising Conversion Funnel")

    # Funnel stages
    funnel_stages = tables["Funnel Stages"].copy()

    # Sort stages in funnel order
    funnel_stages = funnel_stages.sort_values("Stage Order")

    # Calculate funnel metrics
    ad_clicks = tables["ad_clicks"]
    ad_impressions = tables["ad_impressions"]
    attributed_orders = tables["attributed_orders"]
    ad_spend = tables["ad_spend"]

    total_impressions = ad_impressions["impressions"].sum()
    viewable_impressions = ad_impressions["viewable_impressions"].sum()
    total_clicks = ad_clicks["click_id"].count()
    attributed_order_count = attributed_orders["order_id"].nunique()

    total_ad_spend = ad_spend["ad_spend"].sum()

    # Funnel counts
    funnel_counts = {
        "Impressions": total_impressions,
        "Viewable Impressions": viewable_impressions,
        "Clicks": total_clicks,
        "Attributed Delivered Orders": attributed_order_count
    }

    # Conversion rates
    conversion_rates = {
        "Impressions": None,
        "Viewable Impressions": (
            viewable_impressions / total_impressions
            if total_impressions else 0
        ),
        "Clicks": (
            total_clicks / total_impressions
            if total_impressions else 0
        ),
        "Attributed Delivered Orders": (
            attributed_order_count / total_clicks
            if total_clicks else 0
        )
    }

    cpc = total_ad_spend / total_clicks if total_clicks else 0
    cpa = (
        total_ad_spend / attributed_order_count
        if attributed_order_count else 0
    )

    # Prepare chart data
    funnel_stages["Funnel Count"] = funnel_stages["Stage"].map(
        funnel_counts
    )
    funnel_stages["Stage Conversion Rate"] = funnel_stages["Stage"].map(
        conversion_rates
    )

    funnel_stages["CPC"] = cpc
    funnel_stages["CPA"] = cpa

    funnel_stages["Conversion Tooltip"] = (
        funnel_stages["Stage Conversion Rate"]
        .apply(lambda x: "N/A" if pd.isna(x) else f"{x:.2%}")
    )

    fig = px.bar(
        funnel_stages,
        x="Funnel Count",
        y="Stage",
        orientation="h",
        text="Funnel Count",
        custom_data=[
            "Conversion Tooltip",
            "CPC",
            "CPA"
        ],
        title="Advertising Funnel Performance",
        color="Stage",
        category_orders={
            "Stage": funnel_stages["Stage"].tolist()
        }
    )

    fig.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Funnel Count: %{x:,.0f}<br>"
            "Stage Conversion Rate: %{customdata[0]}<br>"
            "CPC: ₹%{customdata[1]:,.2f}<br>"
            "CPA: ₹%{customdata[2]:,.2f}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=430,
        showlegend=False,
        xaxis_title="Funnel Count",
        yaxis_title="",
        margin=dict(t=60, b=30, l=20, r=70),
        yaxis=dict(autorange="reversed")
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="funnel_stages_chart"
    )

def show_city_performance_matrix(tables):
    st.subheader("City-wise Advertising Performance")

    ad_clicks = tables["ad_clicks"].copy()
    ad_spend = tables["ad_spend"].copy()
    attributed = tables["attributed_orders"].copy()
    sessions = tables["sessions"].copy()

    # Standardize city column names
    def get_city_column(df):
        for col in ["City", "CITY", "city"]:
            if col in df.columns:
                return col
        raise KeyError("City column not found")

    ad_clicks = ad_clicks.rename(
        columns={get_city_column(ad_clicks): "City"}
    )
    # Get city for ad_spend through restaurant_id
    restaurants = tables["restaurants"].copy()

    restaurant_city_col = get_city_column(restaurants)

    restaurant_lookup = (
    restaurants[["restaurant_id", restaurant_city_col]]
    .drop_duplicates("restaurant_id")
    .rename(columns={restaurant_city_col: "City"})
)

    ad_spend = ad_spend.merge(
    restaurant_lookup,
    on="restaurant_id",
    how="left"
)
    attributed = attributed.rename(
        columns={get_city_column(attributed): "City"}
    )
    sessions = sessions.rename(
        columns={get_city_column(sessions): "City"}
    )

    # 1. Actual Ad Click Cost
    city_click_cost = (
        ad_clicks.groupby("City", dropna=False)
        .agg(Actual_Click_Cost=("cost_inr", "sum"))
        .reset_index()
    )

    # 2. Total Clicks
    city_clicks = (
        ad_clicks.groupby("City", dropna=False)
        .agg(Total_Clicks=("click_id", "nunique"))
        .reset_index()
    )

    # 3. Total Ad Spend
    city_spend = (
        ad_spend.groupby("City", dropna=False)
        .agg(Total_Ad_Spend=("ad_spend", "sum"))
        .reset_index()
    )

    # 4. Attributed GMV and Orders
    city_attributed = (
        attributed.groupby("City", dropna=False)
        .agg(
            Attributed_GMV=("net_gmv", "sum"),
            Attributed_Orders=("order_id", "nunique")
        )
        .reset_index()
    )

    # 5. Sessions
    city_sessions = (
        sessions.groupby("City", dropna=False)
        .agg(Total_Sessions=("sessions", "sum"))
        .reset_index()
    )

    # Merge city-level metrics
    matrix = city_click_cost.merge(city_clicks, on="City", how="outer")
    matrix = matrix.merge(city_spend, on="City", how="outer")
    matrix = matrix.merge(city_attributed, on="City", how="outer")
    matrix = matrix.merge(city_sessions, on="City", how="outer")

    # Fill missing numeric values
    numeric_cols = [
        "Actual_Click_Cost",
        "Total_Clicks",
        "Total_Ad_Spend",
        "Attributed_GMV",
        "Attributed_Orders",
        "Total_Sessions"
    ]

    matrix[numeric_cols] = matrix[numeric_cols].fillna(0)

    # Calculate CPC and CPA
    matrix["CPC"] = np.where(
        matrix["Total_Clicks"] > 0,
        matrix["Total_Ad_Spend"] / matrix["Total_Clicks"],
        0
    )

    matrix["CPA"] = np.where(
        matrix["Attributed_Orders"] > 0,
        matrix["Total_Ad_Spend"] / matrix["Attributed_Orders"],
        0
    )

    # Final matrix columns
    matrix = matrix[
        [
            "City",
            "Actual_Click_Cost",
            "CPC",
            "CPA",
            "Attributed_GMV",
            "Total_Sessions"
        ]
    ].sort_values("City")

    # Rename columns for display
    matrix = matrix.rename(columns={
        "Actual_Click_Cost": "Ad Click Cost (₹)",
        "CPC": "CPC (₹)",
        "CPA": "CPA (₹)",
        "Attributed_GMV": "Attributed GMV (₹)",
        "Total_Sessions": "Sessions"
    })

    # Display matrix
    st.dataframe(
        matrix.style.format({
            "Ad Click Cost (₹)": "₹{:,.2f}",
            "CPC (₹)": "₹{:,.2f}",
            "CPA (₹)": "₹{:,.2f}",
            "Attributed GMV (₹)": "₹{:,.2f}",
            "Sessions": "{:,.0f}"
        }),
        use_container_width=True,
        hide_index=True,
        height=400
    )

def show_restaurant_gmv_column_chart(tables, top_n=10):
    st.subheader("Restaurant-wise Delivered GMV")

    orders = tables["orders"].copy()
    ad_spend = tables["ad_spend"].copy()
    attributed = tables["attributed_orders"].copy()

    # Delivered GMV by restaurant
    delivered = orders[
        orders["status"].astype(str).str.lower() == "delivered"
    ].copy()

    delivered["Delivered_GMV"] = (
        delivered["items_value_inr"]
        + delivered["delivery_fee_inr"]
        - delivered["discount_inr"]
    )

    restaurant_gmv = (
        delivered.groupby("restaurant_id")
        .agg(Delivered_GMV=("Delivered_GMV", "sum"))
        .reset_index()
    )

    # Total ad spend by restaurant
    restaurant_spend = (
        ad_spend.groupby("restaurant_id")
        .agg(Total_Ad_Spend=("ad_spend", "sum"))
        .reset_index()
    )

    # Attributed GMV by restaurant
    restaurant_attributed = (
        attributed.groupby("restaurant_id")
        .agg(Attributed_GMV=("net_gmv", "sum"))
        .reset_index()
    )

    # Merge data
    chart_data = restaurant_gmv.merge(
        restaurant_spend, on="restaurant_id", how="left"
    )

    chart_data = chart_data.merge(
        restaurant_attributed, on="restaurant_id", how="left"
    )

    chart_data[["Total_Ad_Spend", "Attributed_GMV"]] = (
        chart_data[["Total_Ad_Spend", "Attributed_GMV"]].fillna(0)
    )

    # ROAS by restaurant
    chart_data["ROAS"] = np.where(
        chart_data["Total_Ad_Spend"] > 0,
        chart_data["Attributed_GMV"] / chart_data["Total_Ad_Spend"],
        0
    )

    # Restaurant GMV Rank (Dense Rank)
    chart_data["Restaurant_GMV_Rank"] = (
        chart_data["Delivered_GMV"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )

    # Apply Top N
    chart_data = chart_data[
        chart_data["Restaurant_GMV_Rank"] <= top_n
    ].copy()

    chart_data = chart_data.sort_values(
        "Delivered_GMV", ascending=False
    )

    # Plot
    fig = px.bar(
        chart_data,
        x="restaurant_id",
        y="Delivered_GMV",
        custom_data=[
            "Restaurant_GMV_Rank",
            "ROAS"
        ],
        title=f"Top {top_n} Restaurants by Delivered GMV",
        labels={
            "restaurant_id": "Restaurant ID",
            "Delivered_GMV": "Delivered GMV (₹)"
        }
    )

    fig.update_traces(
        hovertemplate=(
            "<b>Restaurant: %{x}</b><br>"
            "Delivered GMV: ₹%{y:,.2f}<br>"
            "Restaurant GMV Rank: %{customdata[0]}<br>"
            "ROAS: %{customdata[1]:.2f}x"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=450,
        showlegend=False,
        xaxis_title="Restaurant ID",
        yaxis_title="Delivered GMV (₹)",
        xaxis_tickangle=-45,
        margin=dict(t=60, b=80, l=40, r=30)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="restaurant_gmv_column_chart"
    )