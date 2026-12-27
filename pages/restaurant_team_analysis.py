import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


def show_restaurant_kpi_cards(tables):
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

def show_orders_status_donut(tables):

    st.subheader("Orders by Status")

    orders = tables["orders"].copy()

    # Count orders by status
    status_data = (
        orders.groupby("status", dropna=False)["order_id"]
        .count()
        .reset_index(name="Order Count")
    )

    status_data["status"] = (
        status_data["status"]
        .fillna("Unknown")
        .astype(str)
    )

    # Donut chart
    fig = px.pie(
        status_data,
        names="status",
        values="Order Count",
        hole=0.55,
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate=(
            "<b>Status:</b> %{label}<br>"
            "<b>Orders:</b> %{value:,}<br>"
            "<b>Share:</b> %{percent}<extra></extra>"
        ),
        marker=dict(
            line=dict(color="white", width=2)
        )
    )

    fig.update_layout(
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(size=10)
        ),
        font=dict(size=11),
        showlegend=True
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

def show_payment_method_donut(tables):

    st.subheader("Orders by Payment Method")

    orders = tables["orders"].copy()

    # Validate required columns
    required_columns = ["payment_method", "order_id"]

    if not all(col in orders.columns for col in required_columns):
        st.error("Required columns missing from orders table.")
        return

    # Group orders by payment method
    payment_data = (
        orders.groupby("payment_method", dropna=False)["order_id"]
        .count()
        .reset_index(name="Order Count")
    )

    payment_data["payment_method"] = (
        payment_data["payment_method"]
        .fillna("Unknown")
        .astype(str)
    )

    # Donut chart
    fig = px.pie(
        payment_data,
        names="payment_method",
        values="Order Count",
        hole=0.55,
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate=(
            "<b>Payment Method:</b> %{label}<br>"
            "<b>Orders:</b> %{value:,}<br>"
            "<b>Share:</b> %{percent}<extra></extra>"
        ),
        marker=dict(
            line=dict(color="white", width=2)
        )
    )

    fig.update_layout(
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(size=10)
        ),
        font=dict(size=11),
        showlegend=True
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


def show_weekly_gmv_spend_line_restaurant(tables):

    st.subheader("Weekly Attributed GMV vs Ad Spend")

    # Copy required tables
    attributed = tables["attributed_orders"].copy()
    spend = tables["ad_spend"].copy()
    calendar = tables["Calendar2"].copy()

    # Convert date columns
    calendar["Date"] = pd.to_datetime(calendar["Date"])
    attributed["Order_Date"] = pd.to_datetime(attributed["Order_Date"])
    spend["click_date"] = pd.to_datetime(spend["click_date"])

    # Calendar mapping
    calendar_map = calendar[
        ["Date", "Week_Label", "Week_Date_Range"]
    ].drop_duplicates(subset=["Date"])

    # ---------------- ATTRIBUTED GMV ----------------

    attributed = attributed.merge(
        calendar_map,
        left_on="Order_Date",
        right_on="Date",
        how="left"
    )

    attributed["net_gmv"] = pd.to_numeric(
        attributed["net_gmv"], errors="coerce"
    ).fillna(0)

    weekly_gmv = (
        attributed.groupby("Week_Label", as_index=False)
        .agg(Attributed_GMV=("net_gmv", "sum"))
    )

    # ---------------- TOTAL AD SPEND ----------------

    spend = spend.merge(
        calendar_map,
        left_on="click_date",
        right_on="Date",
        how="left"
    )

    spend["ad_spend"] = pd.to_numeric(
        spend["ad_spend"], errors="coerce"
    ).fillna(0)

    weekly_spend = (
        spend.groupby("Week_Label", as_index=False)
        .agg(Total_Ad_Spend=("ad_spend", "sum"))
    )

    # ---------------- COMBINE WEEKLY DATA ----------------

    weekly_data = weekly_gmv.merge(
        weekly_spend,
        on="Week_Label",
        how="outer"
    )

    weekly_data = weekly_data.merge(
        calendar_map[["Week_Label", "Week_Date_Range"]]
        .drop_duplicates(subset=["Week_Label"]),
        on="Week_Label",
        how="left"
    )

    weekly_data[["Attributed_GMV", "Total_Ad_Spend"]] = (
        weekly_data[["Attributed_GMV", "Total_Ad_Spend"]]
        .fillna(0)
    )

    # ROAS = Attributed GMV / Total Ad Spend
    weekly_data["ROAS"] = np.where(
        weekly_data["Total_Ad_Spend"] > 0,
        weekly_data["Attributed_GMV"] / weekly_data["Total_Ad_Spend"],
        0
    )

    # Sort weeks chronologically
    week_order = (
        calendar[["Week_Label", "Date"]]
        .drop_duplicates(subset=["Week_Label"])
        .sort_values("Date")["Week_Label"]
        .tolist()
    )

    weekly_data["Week_Label"] = pd.Categorical(
        weekly_data["Week_Label"],
        categories=week_order,
        ordered=True
    )

    weekly_data = weekly_data.sort_values("Week_Label")

    # ---------------- LINE CHART ----------------

    fig = px.line(
        weekly_data,
        x="Week_Label",
        y=["Attributed_GMV", "Total_Ad_Spend"],
        markers=True,
        custom_data=["ROAS", "Week_Date_Range"],
        labels={
            "Week_Label": "Week",
            "value": "Amount (INR)",
            "variable": "Metric",
            "Attributed_GMV": "Attributed GMV",
            "Total_Ad_Spend": "Total Ad Spend"
        }
    )

    fig.update_traces(
        line=dict(width=2.5),
        marker=dict(size=6),
        hovertemplate=(
            "<b>%{fullData.name}</b><br>"
            "Week: %{x}<br>"
            "Amount: ₹%{y:,.0f}<br>"
            "ROAS: %{customdata[0]:.2f}x<br>"
            "Week Range: %{customdata[1]}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=320,
        margin=dict(l=10, r=10, t=15, b=10),
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            font=dict(size=10)
        ),
        xaxis=dict(
            title="Week",
            categoryorder="array",
            categoryarray=week_order,
            tickfont=dict(size=9)
        ),
        yaxis=dict(
            title="Amount (INR)",
            tickformat=",.0f",
            tickfont=dict(size=9)
        ),
        font=dict(size=10)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


def show_daily_spend_vs_budget(tables):

    st.subheader("Daily Actual Spend vs Budget")

    ad_clicks = tables["ad_clicks"].copy()
    campaigns = tables["campaigns"].copy()
    calendar = tables["Calendar2"].copy()
    budget_week = tables["Budget Week"].copy()

    # ---------------- VISUAL-LEVEL WEEK SLICER ----------------

    week_options = sorted(
        budget_week["Week_Number"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_budget_week = st.selectbox(
        "Budget Week",
        ["All"] + week_options,
        key="daily_budget_week_filter"
    )

    # ---------------- DATE PREPARATION ----------------

    calendar["Date"] = pd.to_datetime(
        calendar["Date"]
    ).dt.normalize()

    ad_clicks["Click_Date"] = pd.to_datetime(
        ad_clicks["Click_Date"]
    ).dt.normalize()

    campaigns["start_date"] = pd.to_datetime(
        campaigns["start_date"]
    ).dt.normalize()

    campaigns["end_date"] = pd.to_datetime(
        campaigns["end_date"]
    ).dt.normalize()

    # ---------------- ACTUAL SPEND ----------------

    ad_clicks["cost_inr"] = pd.to_numeric(
        ad_clicks["cost_inr"],
        errors="coerce"
    ).fillna(0)

    daily_spend = (
        ad_clicks.groupby("Click_Date", as_index=False)
        .agg(Actual_Spend=("cost_inr", "sum"))
        .rename(columns={"Click_Date": "Date"})
    )

    # ---------------- DAILY BUDGET ----------------

    campaigns["daily_budget_inr"] = pd.to_numeric(
        campaigns["daily_budget_inr"],
        errors="coerce"
    ).fillna(0)

    daily_budget = []

    for date in calendar["Date"].drop_duplicates().sort_values():

        active_campaigns = campaigns[
            (campaigns["start_date"] <= date) &
            (
                campaigns["end_date"].isna() |
                (campaigns["end_date"] >= date)
            )
        ]

        daily_budget.append({
            "Date": date,
            "Daily_Budget": active_campaigns[
                "daily_budget_inr"
            ].sum()
        })

    daily_budget = pd.DataFrame(daily_budget)

    # ---------------- COMBINE DATA ----------------

    daily_data = calendar[
        ["Date", "Week_Number"]
    ].drop_duplicates()

    daily_data = daily_data.merge(
        daily_spend,
        on="Date",
        how="left"
    )

    daily_data = daily_data.merge(
        daily_budget,
        on="Date",
        how="left"
    )

    daily_data[["Actual_Spend", "Daily_Budget"]] = (
        daily_data[
            ["Actual_Spend", "Daily_Budget"]
        ].fillna(0)
    )

    # ---------------- APPLY VISUAL-LEVEL FILTER ----------------

    if selected_budget_week != "All":
        daily_data = daily_data[
            daily_data["Week_Number"] == selected_budget_week
        ]

    daily_data = daily_data.sort_values("Date")

    # ---------------- COMBO CHART ----------------

    fig = go.Figure()

    # Column: Actual Spend
    fig.add_trace(
        go.Bar(
            x=daily_data["Date"],
            y=daily_data["Actual_Spend"],
            name="Actual Spend",
            marker_color="#4C78A8",
            hovertemplate=(
                "<b>Date:</b> %{x|%d %b %Y}<br>"
                "<b>Actual Spend:</b> ₹%{y:,.0f}"
                "<extra></extra>"
            )
        )
    )

    # Line: Daily Budget
    fig.add_trace(
        go.Scatter(
            x=daily_data["Date"],
            y=daily_data["Daily_Budget"],
            name="Daily Budget",
            mode="lines",
            line=dict(
                color="#F28E2B",
                width=2.5
            ),
            hovertemplate=(
                "<b>Date:</b> %{x|%d %b %Y}<br>"
                "<b>Daily Budget:</b> ₹%{y:,.0f}"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        height=330,
        margin=dict(l=10, r=10, t=15, b=10),
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            font=dict(size=10)
        ),
        xaxis=dict(
            title="Date",
            tickformat="%d %b",
            tickfont=dict(size=9)
        ),
        yaxis=dict(
            title="Amount (INR)",
            tickformat=",.0f",
            tickfont=dict(size=9)
        ),
        font=dict(size=10),
        barmode="group"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


def show_weekly_orders_clicks_chart(tables):

    st.subheader("Weekly Clicks vs Orders Performance")

    # ---------------- LOAD TABLES ----------------

    ad_clicks = tables["ad_clicks"].copy()
    orders = tables["orders"].copy()
    attributed = tables["attributed_orders"].copy()
    ad_spend = tables["ad_spend"].copy()
    calendar = tables["Calendar2"].copy()

    # ---------------- DATE PREPARATION ----------------

    calendar["Date"] = pd.to_datetime(
        calendar["Date"]
    ).dt.normalize()

    ad_clicks["Click_Date"] = pd.to_datetime(
        ad_clicks["Click_Date"]
    ).dt.normalize()

    orders["Order_Date"] = pd.to_datetime(
        orders["Order_Date"]
    ).dt.normalize()

    attributed["Order_Date"] = pd.to_datetime(
        attributed["Order_Date"]
    ).dt.normalize()

    ad_spend["click_date"] = pd.to_datetime(
        ad_spend["click_date"]
    ).dt.normalize()

    calendar_map = calendar[
        ["Date", "Week_Label", "Week_Number", "Week_Date_Range"]
    ].drop_duplicates(subset=["Date"])

    # ---------------- TOTAL CLICKS ----------------

    clicks_data = ad_clicks.merge(
        calendar_map[["Date", "Week_Label"]],
        left_on="Click_Date",
        right_on="Date",
        how="left"
    )

    weekly_clicks = (
        clicks_data.groupby("Week_Label")
        ["click_id"]
        .nunique()
        .reset_index(name="Total_Clicks")
    )

    # ---------------- TOTAL ORDERS ----------------

    orders = orders[
        orders["status"].astype(str).str.lower() == "delivered"
    ].copy()

    orders_data = orders.merge(
        calendar_map[["Date", "Week_Label"]],
        left_on="Order_Date",
        right_on="Date",
        how="left"
    )

    weekly_orders = (
        orders_data.groupby("Week_Label")
        ["order_id"]
        .count()
        .reset_index(name="Total_Orders")
    )

    # ---------------- ATTRIBUTED DELIVERED ORDERS ----------------

    attributed_data = attributed.merge(
        calendar_map[["Date", "Week_Label"]],
        left_on="Order_Date",
        right_on="Date",
        how="left"
    )

    weekly_attributed = (
        attributed_data.groupby("Week_Label")
        ["order_id"]
        .nunique()
        .reset_index(name="Attributed_Delivered_Orders")
    )

    # ---------------- WEEKLY AD SPEND ----------------

    ad_spend["ad_spend"] = pd.to_numeric(
        ad_spend["ad_spend"],
        errors="coerce"
    ).fillna(0)

    spend_data = ad_spend.merge(
        calendar_map[["Date", "Week_Label"]],
        left_on="click_date",
        right_on="Date",
        how="left"
    )

    weekly_spend = (
        spend_data.groupby("Week_Label")
        .agg(Total_Ad_Spend=("ad_spend", "sum"))
        .reset_index()
    )

    # ---------------- COMBINE WEEKLY DATA ----------------

    weekly_data = (
        calendar[["Week_Label", "Date", "Week_Date_Range"]]
        .drop_duplicates(subset=["Week_Label"])
        .sort_values("Date")
        [["Week_Label", "Week_Date_Range"]]
    )

    for df in [
        weekly_clicks,
        weekly_orders,
        weekly_attributed,
        weekly_spend
    ]:
        weekly_data = weekly_data.merge(
            df,
            on="Week_Label",
            how="left"
        )

    numeric_columns = [
        "Total_Clicks",
        "Total_Orders",
        "Attributed_Delivered_Orders",
        "Total_Ad_Spend"
    ]

    weekly_data[numeric_columns] = (
        weekly_data[numeric_columns].fillna(0)
    )

    # ---------------- TOOLTIP MEASURES ----------------

    # Click-to-Order Conversion Rate
    weekly_data["Stage_Conversion_Rate"] = np.where(
        weekly_data["Total_Clicks"] > 0,
        weekly_data["Attributed_Delivered_Orders"] /
        weekly_data["Total_Clicks"],
        0
    )

    # CPC = Total Ad Spend / Total Clicks
    weekly_data["CPC"] = np.where(
        weekly_data["Total_Clicks"] > 0,
        weekly_data["Total_Ad_Spend"] /
        weekly_data["Total_Clicks"],
        0
    )

    # CPA = Total Ad Spend / Attributed Delivered Orders
    weekly_data["CPA"] = np.where(
        weekly_data["Attributed_Delivered_Orders"] > 0,
        weekly_data["Total_Ad_Spend"] /
        weekly_data["Attributed_Delivered_Orders"],
        0
    )

    # ---------------- CLUSTERED COLUMN CHART ----------------

    fig = go.Figure()

    chart_series = [
        ("Total_Clicks", "Total Clicks", "#4C78A8"),
        ("Total_Orders", "Total Orders", "#59A14F"),
        (
            "Attributed_Delivered_Orders",
            "Attributed Delivered Orders",
            "#F28E2B"
        )
    ]

    for column, label, color in chart_series:

        fig.add_trace(
            go.Bar(
                x=weekly_data["Week_Label"],
                y=weekly_data[column],
                name=label,
                marker_color=color,
                customdata=weekly_data[
                    [
                        "Stage_Conversion_Rate",
                        "CPC",
                        "CPA",
                        "Week_Date_Range"
                    ]
                ].to_numpy(),
                hovertemplate=(
                    "<b>" + label + "</b><br>"
                    "Week: %{x}<br>"
                    "Count: %{y:,.0f}<br>"
                    "Stage Conversion Rate: %{customdata[0]:.2%}<br>"
                    "CPC: ₹%{customdata[1]:,.2f}<br>"
                    "CPA: ₹%{customdata[2]:,.2f}<br>"
                    "Week Range: %{customdata[3]}"
                    "<extra></extra>"
                )
            )
        )

    fig.update_layout(
        height=330,
        barmode="group",
        bargap=0.20,
        bargroupgap=0.08,
        margin=dict(l=10, r=10, t=15, b=10),
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            font=dict(size=9)
        ),
        xaxis=dict(
            title="Week",
            tickfont=dict(size=9)
        ),
        yaxis=dict(
            title="Number of Orders / Clicks",
            tickformat=",",
            tickfont=dict(size=9)
        ),
        font=dict(size=10)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


def show_restaurant_alerts(tables):

    st.subheader("Campaign Performance Alerts")

    ad_clicks = tables["ad_clicks"].copy()
    ad_spend = tables["ad_spend"].copy()
    attributed = tables["attributed_orders"].copy()
    campaigns = tables["campaigns"].copy()

    alerts = []

    # ---------------- BUDGET ALERT ----------------

    campaigns["daily_budget_inr"] = pd.to_numeric(
        campaigns["daily_budget_inr"], errors="coerce"
    ).fillna(0)

    total_budget = campaigns["daily_budget_inr"].sum()

    total_spend = pd.to_numeric(
        ad_clicks["cost_inr"], errors="coerce"
    ).fillna(0).sum()

    if total_spend > total_budget and total_budget > 0:
        alerts.append((
            "error",
            "Budget exceeded!",
            f"You have spent ₹{total_spend:,.0f} against a budget "
            f"of ₹{total_budget:,.0f}. Review your campaigns."
        ))
    else:
        alerts.append((
            "success",
            "Budget status healthy",
            f"Spend: ₹{total_spend:,.0f} | "
            f"Budget reference: ₹{total_budget:,.0f}."
        ))

    # ---------------- ROAS ALERT ----------------

    total_ad_spend = pd.to_numeric(
        ad_spend["ad_spend"], errors="coerce"
    ).fillna(0).sum()

    attributed_gmv = pd.to_numeric(
        attributed["net_gmv"], errors="coerce"
    ).fillna(0).sum()

    roas = (
        attributed_gmv / total_ad_spend
        if total_ad_spend > 0 else 0
    )

    if roas < 3:
        alerts.append((
            "warning",
            "ROAS below target",
            f"Your campaign is generating ₹{roas:.2f} in "
            "attributed sales for every ₹1 spent, below the 3x target."
        ))
    else:
        alerts.append((
            "success",
            "ROAS target achieved",
            f"Your current ROAS is {roas:.2f}x, meeting the 3x target."
        ))

    # ---------------- CTR ALERT ----------------

    total_clicks = ad_clicks["click_id"].nunique()

    impressions = tables["ad_impressions"].copy()

    total_impressions = pd.to_numeric(
        impressions["impressions"], errors="coerce"
    ).fillna(0).sum()

    ctr = (
        total_clicks / total_impressions * 100
        if total_impressions > 0 else 0
    )

    if ctr < 2:
        alerts.append((
            "warning",
            "CTR below benchmark",
            f"Your current CTR is {ctr:.2f}%, below the 2% benchmark. "
            "Review ad visibility and creative relevance."
        ))
    else:
        alerts.append((
            "success",
            "CTR performance healthy",
            f"Your current CTR is {ctr:.2f}%, meeting the 2% benchmark."
        ))

    # ---------------- CPC ALERT ----------------

    cpc = (
        total_ad_spend / total_clicks
        if total_clicks > 0 else 0
    )

    if cpc > 10:
        alerts.append((
            "warning",
            "CPC increased",
            f"Your average CPC is ₹{cpc:.2f}, above the ₹10 "
            "reference. Review whether higher costs are generating "
            "additional orders."
        ))
    else:
        alerts.append((
            "success",
            "CPC under control",
            f"Your average CPC is ₹{cpc:.2f}, within the ₹10 reference."
        ))

    # ---------------- DISPLAY ALERTS ----------------

    for alert_type, title, message in alerts:

        with st.container(border=True):

            col1, col2 = st.columns([0.08, 0.92])

            with col1:
                if alert_type == "error":
                    st.markdown("🔴")
                elif alert_type == "warning":
                    st.markdown("🟠")
                else:
                    st.markdown("🟢")

            with col2:
                st.markdown(f"**{title}**")
                st.caption(message)
