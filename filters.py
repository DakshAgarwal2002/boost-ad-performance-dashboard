
import pandas as pd


def apply_page_filters(
    tables,
    selected_city="All",
    selected_platform="All",
    selected_week="All",
    selected_top_n=10
):
    filtered = tables.copy()

    def find_col(df, candidates):
        for col in candidates:
            if col in df.columns:
                return col
        return None

    def filter_common(df):
        df = df.copy()

        # City filter
        city_col = find_col(df, ["City", "CITY", "city"])
        if selected_city != "All" and city_col:
            df = df[df[city_col].astype(str) == str(selected_city)]

        # Platform filter
        platform_col = find_col(
            df, ["platform", "Platform", "platform_click"]
        )
        if selected_platform != "All" and platform_col:
            df = df[
                df[platform_col].astype(str) == str(selected_platform)
            ]

        # Week filter
        if selected_week != "All":
            if "Week_Label" in df.columns:
                df = df[df["Week_Label"].astype(str) == str(selected_week)]
            else:
                date_col = find_col(
                    df,
                    [
                        "Order_Date", "Click_Date", "click_date",
                        "date", "Date", "click_ts", "order_ts"
                    ]
                )

                if date_col:
                    calendar = tables["Calendar2"].copy()
                    calendar["Date"] = pd.to_datetime(
                        calendar["Date"], errors="coerce"
                    ).dt.normalize()

                    selected_dates = calendar.loc[
                        calendar["Week_Label"].astype(str) == str(selected_week),
                        "Date"
                    ].dropna()

                    df_dates = pd.to_datetime(
                        df[date_col], errors="coerce"
                    ).dt.normalize()

                    df = df[df_dates.isin(selected_dates)]

        return df

    # Apply City, Platform and Week filters to all fact tables
    for name, df in tables.items():
        if name in [
            "City", "dim_platform", "Top N", "Funnel Stages",
            "Budget Week"
        ]:
            continue

        filtered[name] = filter_common(df)

    # Find the Top N restaurants using filtered delivered GMV
    orders = filtered["orders"].copy()

    delivered = orders[
        orders["status"].astype(str).str.lower() == "delivered"
    ].copy()

    delivered["Delivered_GMV"] = (
        delivered["items_value_inr"]
        + delivered["delivery_fee_inr"]
        - delivered["discount_inr"]
    )

    top_restaurants = (
        delivered.groupby("restaurant_id")["Delivered_GMV"]
        .sum()
        .sort_values(ascending=False)
        .head(int(selected_top_n))
        .index
    )

    top_restaurants = set(top_restaurants)

    # Apply Top N restaurant selection to restaurant-level tables
    restaurant_tables = [
        "orders",
        "attributed_orders",
        "ad_clicks",
        "ad_spend",
        "ad_impressions",
        "campaigns",
        "restaurants"
    ]

    for name in restaurant_tables:
        if name not in filtered:
            continue

        df = filtered[name].copy()
        restaurant_col = find_col(
            df, ["restaurant_id", "restaurant_id_dimension"]
        )

        if restaurant_col:
            filtered[name] = df[
                df[restaurant_col].isin(top_restaurants)
            ].copy()

    return filtered
