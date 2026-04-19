import os
from datetime import timezone, datetime

import pandas as pd
from google.cloud import bigquery

from app.common.logger import get_logger
from app.settings import RECIPE_SCD_FILE

logger = get_logger("scd_lookup")

PANDAS_SAFE_MAX_TS = pd.Timestamp("2262-04-11 00:00:00+00:00")


def safe_pandas_timestamp(value):
    """
    Convert a BigQuery timestamp / Python datetime into a pandas-safe UTC timestamp.
    If the value is too large (e.g., 9999-12-31), cap it to pandas max-safe timestamp.
    """
    if value is None:
        return PANDAS_SAFE_MAX_TS

    # If it's already a Python datetime from BigQuery client
    if isinstance(value, datetime):
        dt = value
    else:
        dt = pd.Timestamp(value).to_pydatetime()

    # Make timezone-aware UTC
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)

    # Cap out-of-range timestamps
    if dt.year > 2262:
        logger.warning(f"Capping out-of-range timestamp {dt} to {PANDAS_SAFE_MAX_TS}")
        return PANDAS_SAFE_MAX_TS

    return pd.Timestamp(dt)


def load_recipe_scd() -> pd.DataFrame:
    logger.info(f"Loading recipe SCD reference from {RECIPE_SCD_FILE}")

    use_bigquery_scd = os.getenv("USE_BIGQUERY_SCD", "false").lower() == "true"

    if use_bigquery_scd:
        return load_recipe_scd_from_bigquery()

    df = pd.read_csv(RECIPE_SCD_FILE)

    df["effective_from"] = pd.to_datetime(df["effective_from"], utc=True)
    df["effective_to"] = pd.to_datetime(df["effective_to"], utc=True)

    logger.info(f"Loaded {len(df)} recipe SCD rows")
    return df


# Loads recipe SCD reference from BigQuery dimension table.
def load_recipe_scd_from_bigquery():
    project_id = os.getenv("GCP_PROJECT_ID")
    dataset_id = os.getenv("BQ_SILVER_DATASET")
    table_id = os.getenv("BQ_RECIPE_DIM_TABLE")

    full_table = f"{project_id}.{dataset_id}.{table_id}"
    logger.info(f"Loading recipe SCD reference from BigQuery table: {full_table}")

    client = bigquery.Client(project=project_id)

    query = f"""
        SELECT
            food_name,
            ingredient_name,
            standard_qty_g,
            effective_from,
            effective_to,
            is_current,
            recipe_version
        FROM `{full_table}`
    """

    query_job = client.query(query)
    rows = query_job.result()

    records = []
    for row in rows:
        records.append({
            "food_name": row["food_name"],
            "ingredient_name": row["ingredient_name"],
            "standard_qty_g": row["standard_qty_g"],
            "effective_from": safe_pandas_timestamp(row["effective_from"]),
            "effective_to": safe_pandas_timestamp(row["effective_to"]),
            "is_current": row["is_current"],
            "recipe_version": row["recipe_version"]
        })

    if not records:
        logger.warning(f"No rows found in recipe SCD BigQuery table: {full_table}")

    df = pd.DataFrame(records)

    logger.info(f"Loaded {len(df)} recipe SCD rows from BigQuery")
    return df


# def get_standard_recipe(food_name: str, ingredient_name: str, event_timestamp, recipe_df):
#     # Ensure event_timestamp is UTC pandas Timestamp
#     if not isinstance(event_timestamp, pd.Timestamp):
#         event_ts = pd.Timestamp(event_timestamp)
#     else:
#         event_ts = event_timestamp
#
#     if event_ts.tzinfo is None:
#         event_ts = event_ts.tz_localize("UTC")
#     else:
#         event_ts = event_ts.tz_convert("UTC")
#
#     logger.info(
#         f"SCD lookup started food_name={food_name}, ingredient_name={ingredient_name}, event_ts={event_ts}"
#     )
#
#     # Debug: exact key match count first
#     key_match_df = recipe_df[
#         (recipe_df["food_name"] == food_name) &
#         (recipe_df["ingredient_name"] == ingredient_name)
#         ]
#     logger.info(f"SCD key match rows count={len(key_match_df)}")
#
#     # Actual SCD validity match
#     filtered_df = recipe_df[
#         (recipe_df["food_name"] == food_name) &
#         (recipe_df["ingredient_name"] == ingredient_name) &
#         (recipe_df["effective_from"] <= event_ts) &
#         (recipe_df["effective_to"] >= event_ts)
#         ]
#
#     logger.info(f"SCD valid time match rows count={len(filtered_df)}")
#
#     if filtered_df.empty:
#         logger.warning(
#             f"No SCD match for food_name={food_name}, ingredient_name={ingredient_name}, event_ts={event_ts}"
#         )
#         return None
#
#     if "recipe_version" in filtered_df.columns:
#         scd_record = filtered_df.sort_values("recipe_version", ascending=False).iloc[0]
#     else:
#         scd_record = filtered_df.iloc[0]
#
#     logger.info(
#         f"SCD match found food_name={food_name}, ingredient_name={ingredient_name}, "
#         f"recipe_version={scd_record.get('recipe_version')}, "
#         f"standard_qty_g={scd_record.get('standard_qty_g')}"
#     )
#
#     return scd_record
def get_standard_recipe(food_name: str, ingredient_name: str, event_timestamp, recipe_df):
    # Ensure event_timestamp is a UTC pandas Timestamp
    if not isinstance(event_timestamp, pd.Timestamp):
        event_ts = pd.Timestamp(event_timestamp)
    else:
        event_ts = event_timestamp

    if event_ts.tzinfo is None:
        event_ts = event_ts.tz_localize("UTC")
    else:
        event_ts = event_ts.tz_convert("UTC")

    # Filter SCD dataframe
    mask = (
            (recipe_df["food_name"] == food_name) &
            (recipe_df["ingredient_name"] == ingredient_name) &
            (recipe_df["effective_from"] <= event_ts) &
            (recipe_df["effective_to"] >= event_ts)
    )

    filtered_df = recipe_df.loc[mask]

    if filtered_df.empty:
        # No matching SCD record found
        return None

    # Pick the latest recipe_version if it exists, otherwise just take the first row
    if "recipe_version" in filtered_df.columns:
        scd_record = filtered_df.sort_values("recipe_version", ascending=False).iloc[0]
    else:
        scd_record = filtered_df.iloc[0]

    return scd_record
