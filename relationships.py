
import pandas as pd


# ============================================================
# POWER BI RELATIONSHIP CONFIGURATION
# ============================================================

# Only relationships between actual model tables are included.
# LocalDateTable_* relationships are intentionally excluded.

RELATIONSHIPS = [
    # Orders
    {
        "from": "orders",
        "from_column": "restaurant_id",
        "to": "restaurants",
        "to_column": "restaurant_id",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "orders",
        "from_column": "Order_Date",
        "to": "Calendar2",
        "to_column": "Date",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "orders",
        "from_column": "city",
        "to": "City",
        "to_column": "City",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "orders",
        "from_column": "platform",
        "to": "dim_platform",
        "to_column": "platform",
        "active": True,
        "cardinality": "many_to_one"
    },

    # Attributed Orders
    {
        "from": "attributed_orders",
        "from_column": "restaurant_id",
        "to": "restaurants",
        "to_column": "restaurant_id",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "attributed_orders",
        "from_column": "campaign_id",
        "to": "campaigns",
        "to_column": "campaign_id",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "attributed_orders",
        "from_column": "Order_Date",
        "to": "Calendar2",
        "to_column": "Date",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "attributed_orders",
        "from_column": "city",
        "to": "City",
        "to_column": "City",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "attributed_orders",
        "from_column": "platform",
        "to": "dim_platform",
        "to_column": "platform",
        "active": True,
        "cardinality": "many_to_one"
    },

    # Ad Clicks
    {
        "from": "ad_clicks",
        "from_column": "restaurant_id",
        "to": "restaurants",
        "to_column": "restaurant_id",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "ad_clicks",
        "from_column": "Click_Date",
        "to": "Calendar2",
        "to_column": "Date",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "ad_clicks",
        "from_column": "city",
        "to": "City",
        "to_column": "City",
        "active": True,
        "cardinality": "many_to_one"
    },

    # Ad Impressions
    {
        "from": "ad_impressions",
        "from_column": "campaign_id",
        "to": "campaigns",
        "to_column": "campaign_id",
        "active": True,
        "cardinality": "many_to_one"
    },

    # Ad Spend
    {
        "from": "ad_spend",
        "from_column": "click_id",
        "to": "ad_clicks",
        "to_column": "click_id",
        "active": True,
        "cardinality": "one_to_one"
    },

    # Sessions
    {
        "from": "sessions",
        "from_column": "city",
        "to": "City",
        "to_column": "City",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "sessions",
        "from_column": "platform",
        "to": "dim_platform",
        "to_column": "platform",
        "active": True,
        "cardinality": "many_to_one"
    },
    {
        "from": "sessions",
        "from_column": "date",
        "to": "Calendar2",
        "to_column": "Date",
        "active": True,
        "cardinality": "many_to_one"
    },
]


# Inactive relationships from Power BI.
# These are not automatically applied.

INACTIVE_RELATIONSHIPS = [
    {
        "from": "campaigns",
        "from_column": "restaurant_id",
        "to": "restaurants",
        "to_column": "restaurant_id",
        "cardinality": "one_to_one"
    },
    {
        "from": "orders",
        "from_column": "order_id",
        "to": "attributed_orders",
        "to_column": "order_id",
        "cardinality": "one_to_one"
    },
    {
        "from": "ad_spend",
        "from_column": "restaurant_id",
        "to": "restaurants",
        "to_column": "restaurant_id",
        "cardinality": "many_to_one"
    },
    {
        "from": "ad_spend",
        "from_column": "campaign_id",
        "to": "campaigns",
        "to_column": "campaign_id",
        "cardinality": "many_to_one"
    },
    {
        "from": "ad_clicks",
        "from_column": "platform",
        "to": "dim_platform",
        "to_column": "platform",
        "cardinality": "many_to_one"
    },
]


# ============================================================
# VALIDATION FUNCTIONS
# ============================================================
def get_table(tables, table_name):
    """Retrieve a table without making an unnecessary full copy."""

    if table_name not in tables:
        raise KeyError(
            f"Table '{table_name}' not found. "
            f"Available tables: {list(tables.keys())}"
        )

    return tables[table_name]


def validate_key(df, column, table_name):
    """Check whether a dimension key is unique."""

    if column not in df.columns:
        raise KeyError(
            f"Column '{column}' not found in '{table_name}'."
        )

    duplicates = df[column].duplicated(keep=False)

    if duplicates.any():
        raise ValueError(
            f"Duplicate values found in "
            f"{table_name}.{column}. "
            "Cannot safely perform this dimension join."
        )


# ============================================================
# DATE NORMALIZATION
# ============================================================

def normalize_date(df, column):
    """Normalize a date column without modifying the input."""

    if column not in df.columns:
        return df

    dates = pd.to_datetime(df[column], errors="coerce").dt.normalize()

    if df[column].equals(dates):
        return df

    result = df.copy()
    result[column] = dates
    return result


# ============================================================
# GENERIC RELATIONSHIP JOIN
# ============================================================

def apply_relationship(
    left_df,
    right_df,
    left_key,
    right_key,
    relationship="many_to_one",
    suffixes=("", "_dimension")
):
    """Apply a relationship with cardinality validation."""

    if left_key not in left_df.columns:
        raise KeyError(f"Missing left key: {left_key}")

    if right_key not in right_df.columns:
        raise KeyError(f"Missing right key: {right_key}")

    if relationship in ("many_to_one", "one_to_one"):
        validate_key(right_df, right_key, "right table")

    if relationship == "one_to_one":
        if left_df[left_key].duplicated().any():
            raise ValueError(
                f"Left key '{left_key}' is not unique."
            )

    return left_df.merge(
        right_df,
        left_on=left_key,
        right_on=right_key,
        how="left",
        validate=relationship,
        suffixes=suffixes
    )


# ============================================================
# ENRICH FACT TABLES WITH DIMENSIONS
# ============================================================

def build_relationships(tables):
    """
    Prepare fact tables using active Power BI relationships.

    Original tables remain unchanged.
    Returns a dictionary of enriched DataFrames.
    """

    result = {}

    # Load dimensions
    restaurants = get_table(tables, "restaurants")
    campaigns = get_table(tables, "campaigns")
    calendar = get_table(tables, "Calendar2")
    city = get_table(tables, "City")
    platform = get_table(tables, "dim_platform")

    # Normalize calendar date
    calendar = normalize_date(calendar, "Date")

    # ---------------- ORDERS ----------------

    orders = get_table(tables, "orders")
    orders = normalize_date(orders, "Order_Date")

    orders = apply_relationship(
        orders, restaurants,
        "restaurant_id", "restaurant_id"
    )

    orders = apply_relationship(
        orders, calendar,
        "Order_Date", "Date"
    )

    orders = apply_relationship(
        orders, city,
        "city", "City"
    )

    orders = apply_relationship(
        orders, platform,
        "platform", "platform"
    )

    result["orders"] = orders

    # ---------------- ATTRIBUTED ORDERS ----------------

    attributed = get_table(tables, "attributed_orders")
    attributed = normalize_date(attributed, "Order_Date")

    attributed = apply_relationship(
        attributed, restaurants,
        "restaurant_id", "restaurant_id"
    )

    attributed = apply_relationship(
        attributed, campaigns,
        "campaign_id", "campaign_id"
    )

    attributed = apply_relationship(
        attributed, calendar,
        "Order_Date", "Date"
    )

    attributed = apply_relationship(
        attributed, city,
        "city", "City"
    )

    attributed = apply_relationship(
        attributed, platform,
        "platform", "platform"
    )

    result["attributed_orders"] = attributed

    # ---------------- AD CLICKS ----------------

    clicks = get_table(tables, "ad_clicks")
    clicks = normalize_date(clicks, "Click_Date")

    clicks = apply_relationship(
        clicks, restaurants,
        "restaurant_id", "restaurant_id"
    )

    clicks = apply_relationship(
        clicks, calendar,
        "Click_Date", "Date"
    )

    clicks = apply_relationship(
        clicks, city,
        "city", "City"
    )

    result["ad_clicks"] = clicks

    # ---------------- AD IMPRESSIONS ----------------

    impressions = get_table(tables, "ad_impressions")

    impressions = apply_relationship(
        impressions, campaigns,
        "campaign_id", "campaign_id"
    )

    result["ad_impressions"] = impressions

    # ---------------- AD SPEND ----------------

    spend = get_table(tables, "ad_spend")

    # Active click_id relationship only.
    # Do not automatically apply inactive campaign
    # or restaurant relationships.

    click_lookup = get_table(tables, "ad_clicks")

    spend = apply_relationship(
        spend,
        click_lookup,
        "click_id",
        "click_id",
        relationship="one_to_one",
        suffixes=("", "_click")
    )

    result["ad_spend"] = spend

    # ---------------- SESSIONS ----------------

    sessions = get_table(tables, "sessions")
    sessions = normalize_date(sessions, "date")

    sessions = apply_relationship(
        sessions, city,
        "city", "City"
    )

    sessions = apply_relationship(
        sessions, platform,
        "platform", "platform"
    )

    sessions = apply_relationship(
        sessions, calendar,
        "date", "Date"
    )

    result["sessions"] = sessions

    return result


# ============================================================
# OPTIONAL: ACTIVATE INACTIVE RELATIONSHIPS
# ============================================================

def apply_inactive_relationship(
    tables,
    from_table,
    to_table,
    from_column,
    to_column,
    relationship="many_to_one"
):
    """
    Explicitly activate an inactive relationship
    for a specific calculation or analysis.
    """

    left = get_table(tables, from_table)
    right = get_table(tables, to_table)

    return apply_relationship(
        left,
        right,
        from_column,
        to_column,
        relationship=relationship
    )
