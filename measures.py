
import pandas as pd
import numpy as np


# ============================================================
# 1. CORE MEASURES
# ============================================================

def total_clicks(tables):
    return tables["ad_clicks"]["click_id"].nunique()


def actual_spend(tables):
    return tables["ad_clicks"]["cost_inr"].sum()


def max_daily_spend(tables):
    df = tables["ad_clicks"].copy()

    if df.empty:
        return 0

    df["Click_Date"] = pd.to_datetime(df["Click_Date"])
    daily_spend = df.groupby("Click_Date")["cost_inr"].sum()

    return daily_spend.max() if not daily_spend.empty else 0


def total_impressions(tables):
    return tables["ad_impressions"]["impressions"].sum()


def viewable_impressions(tables):
    return tables["ad_impressions"]["viewable_impressions"].sum()


# ============================================================
# 2. GMV AND ORDER MEASURES
# ============================================================

def delivered_gmv(tables):
    df = tables["orders"]

    delivered = df[df["status"].astype(str).str.lower() == "delivered"]

    return (
        delivered["items_value_inr"].sum()
        + delivered["delivery_fee_inr"].sum()
        - delivered["discount_inr"].sum()
    )


def total_orders(tables):
    df = tables["orders"]

    delivered = df[df["status"].astype(str).str.lower() == "delivered"]

    return delivered["order_id"].count()


def attributed_gmv(tables):
    return tables["attributed_orders"]["net_gmv"].sum()


def attributed_delivered_orders(tables):
    return tables["attributed_orders"]["order_id"].nunique()


# ============================================================
# 3. AD SPEND AND ROAS
# ============================================================

def total_ad_spend(tables):
    return tables["ad_spend"]["ad_spend"].sum()


def roas(tables):
    spend = total_ad_spend(tables)

    if pd.isna(spend) or spend == 0:
        return 0

    return attributed_gmv(tables) / spend


def roas_color(tables):
    value = attributed_gmv(tables)

    if pd.isna(value):
        return "#E4E5E7"
    elif value >= 4000000:
        return "#C6EFCE"
    elif value >= 3000000:
        return "#FFEB9C"

    return "#FFC7CE"


# ============================================================
# 4. AD PERFORMANCE MEASURES
# ============================================================

def viewability_rate(tables):
    impressions = total_impressions(tables)

    if impressions == 0:
        return 0

    return viewable_impressions(tables) / impressions


def ctr(tables):
    impressions = total_impressions(tables)

    if impressions == 0:
        return 0

    return total_clicks(tables) / impressions


def click_to_order_rate(tables):
    clicks = total_clicks(tables)

    if clicks == 0:
        return 0

    return attributed_delivered_orders(tables) / clicks


def cpc(tables):
    clicks = total_clicks(tables)

    if clicks == 0:
        return 0

    return total_ad_spend(tables) / clicks


def cpa(tables):
    orders = attributed_delivered_orders(tables)

    if orders == 0:
        return 0

    return total_ad_spend(tables) / orders


def ctr_color(tables):
    value = ctr(tables)

    if pd.isna(value):
        return "#E4E5E7"
    elif value >= 0.003:
        return "#C6EFCE"
    elif value >= 0.002:
        return "#FFEB9C"

    return "#FFC7CE"


def cpa_color(tables):
    value = cpa(tables)

    if pd.isna(value):
        return "#E4E5E7"
    elif value <= 130:
        return "#C6EFCE"
    elif value <= 140:
        return "#FFEB9C"

    return "#FFC7CE"


# ============================================================
# 5. TOP N AND RESTAURANT RANKING
# ============================================================

def selected_top_n(selected_value=10):
    return selected_value if selected_value in [5, 10, 20, 50] else 10


def restaurant_gmv_rank(tables):
    df = tables["orders"].copy()

    delivered = df[
        df["status"].astype(str).str.lower() == "delivered"
    ].copy()

    delivered["gmv"] = (
        delivered["items_value_inr"]
        + delivered["delivery_fee_inr"]
        - delivered["discount_inr"]
    )

    ranking = (
        delivered.groupby("restaurant_id")["gmv"]
        .sum()
        .reset_index()
        .rename(columns={"gmv": "delivered_gmv"})
    )

    ranking["rank"] = ranking["delivered_gmv"].rank(
        method="dense",
        ascending=False
    ).astype(int)

    return ranking.sort_values("rank")


def show_top_n_restaurant(tables, selected_value=10):
    ranking = restaurant_gmv_rank(tables)

    n = selected_top_n(selected_value)

    return ranking[ranking["rank"] <= n].copy()


# ============================================================
# 6. BUDGET MEASURES
# ============================================================

def show_budget_day(
    tables,
    selected_week=None,
    week_is_selected=False,
    axis_date=None
):
    clicks = tables["ad_clicks"].copy()

    if clicks.empty:
        return 0

    clicks["Click_Date"] = pd.to_datetime(clicks["Click_Date"])

    last_data_date = clicks["Click_Date"].max()

    if week_is_selected and selected_week is not None:

        calendar = tables["Calendar2"]

        selected_dates = calendar[
            calendar["Week_Number"] == selected_week
        ]["Date"]

        return int(
            pd.to_datetime(axis_date) in
            pd.to_datetime(selected_dates).values
        ) if axis_date is not None else 0

    if axis_date is None or pd.isna(last_data_date):
        return 0

    axis_date = pd.to_datetime(axis_date)

    return int(
        last_data_date - pd.Timedelta(days=6)
        <= axis_date
        <= last_data_date
    )


def daily_budget(tables, selected_restaurant_ids=None):
    campaigns = tables["campaigns"].copy()

    if selected_restaurant_ids is not None:
        campaigns = campaigns[
            campaigns["restaurant_id"].isin(selected_restaurant_ids)
        ]

    return campaigns["daily_budget_inr"].sum()


def budget_utilization(tables, selected_restaurant_ids=None):
    budget = daily_budget(tables, selected_restaurant_ids)
    spend = actual_spend(tables)

    if budget == 0:
        return 0

    return spend / budget


def test_spend_without_date(tables):
    # Equivalent to removing Calendar2 filters.
    # Assumes tables contain the original, unfiltered source data.
    return tables["ad_clicks"]["cost_inr"].sum()


# ============================================================
# 7. FUNNEL MEASURES
# ============================================================

def funnel_count(tables, stage_order):
    stage_measures = {
        1: total_impressions,
        2: viewable_impressions,
        3: total_clicks,
        4: attributed_delivered_orders
    }

    measure = stage_measures.get(stage_order)

    if measure is None:
        return np.nan

    return measure(tables)


def stage_conversion_rate(tables, stage_order):
    stage_measures = {
        2: viewability_rate,
        3: ctr,
        4: click_to_order_rate
    }

    measure = stage_measures.get(stage_order)

    if measure is None:
        return np.nan

    return measure(tables)


# ============================================================
# 8. ALL MEASURES IN ONE FUNCTION
# ============================================================

def get_all_measures(
    tables,
    selected_top_n_value=10,
    selected_restaurant_ids=None
):

    return {
        "Total Clicks": total_clicks(tables),
        "Actual Spend": actual_spend(tables),
        "Max Daily Spend": max_daily_spend(tables),

        "Total Impressions": total_impressions(tables),
        "Viewable Impressions": viewable_impressions(tables),

        "Delivered GMV": delivered_gmv(tables),
        "Total Orders": total_orders(tables),

        "Attributed GMV": attributed_gmv(tables),
        "Attributed Delivered Orders": attributed_delivered_orders(tables),

        "Total Ad Spend": total_ad_spend(tables),
        "ROAS": roas(tables),
        "ROAS Color": roas_color(tables),

        "Viewability Rate": viewability_rate(tables),
        "CTR": ctr(tables),
        "Click-to-Order Rate": click_to_order_rate(tables),
        "CPC": cpc(tables),
        "CPA": cpa(tables),

        "CTR Color": ctr_color(tables),
        "CPA Color": cpa_color(tables),

        "Selected Top N": selected_top_n(selected_top_n_value),

        "Restaurant GMV Rank": restaurant_gmv_rank(tables),
        "Show Top N Restaurant": show_top_n_restaurant(
            tables, selected_top_n_value
        ),

        "Daily Budget": daily_budget(
            tables, selected_restaurant_ids
        ),

        "Budget Utilization %": budget_utilization(
            tables, selected_restaurant_ids
        ),

        "Test Spend Without Date": test_spend_without_date(tables)
    }
