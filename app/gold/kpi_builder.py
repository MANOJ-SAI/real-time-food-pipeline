import pandas as pd

from app.common.file_utils import jsonl_to_dataframe, write_dataframe_csv_parquet
from app.common.logger import get_logger
from app.settings import (
    GOLD_FOOD_SUMMARY_CSV,
    GOLD_FOOD_SUMMARY_PARQUET,
    GOLD_KITCHEN_SUMMARY_CSV,
    GOLD_KITCHEN_SUMMARY_PARQUET,
    GOLD_RECIPE_COMPLIANCE_CSV,
    GOLD_RECIPE_COMPLIANCE_PARQUET,
    SILVER_CURATED_JSONL_FILE,
    SILVER_CURATED_CSV_FILE,
    SILVER_CURATED_PARQUET_FILE,
    SILVER_ERROR_JSONL_FILE,
    SILVER_ERROR_CSV_FILE,
    SILVER_ERROR_PARQUET_FILE,
)

logger = get_logger("KPI Builder")


def materialize_silver_outputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    logger.info("Materializing Silver curated/error JSONL to CSV + Parquet")

    curated_df = jsonl_to_dataframe(SILVER_CURATED_JSONL_FILE)
    error_df = jsonl_to_dataframe(SILVER_ERROR_JSONL_FILE)

    if not curated_df.empty:
        write_dataframe_csv_parquet(
            curated_df,
            SILVER_CURATED_CSV_FILE,
            SILVER_CURATED_PARQUET_FILE
        )
    else:
        logger.warning("Curated Silver is empty; skipping curated CSV/Parquet write")

    if not error_df.empty:
        write_dataframe_csv_parquet(
            error_df,
            SILVER_ERROR_CSV_FILE,
            SILVER_ERROR_PARQUET_FILE
        )
    else:
        logger.warning("Error Silver is empty; skipping error CSV/Parquet write")

    return curated_df, error_df


def build_recipe_compliance_summary(curated_df: pd.DataFrame) -> pd.DataFrame:
    if curated_df.empty:
        logger.warning("Curated DataFrame empty; recipe compliance summary not built")
        return pd.DataFrame()

    df = curated_df.copy()

    summary = (
        df.groupby(["food_name", "ingredient_name", "recipe_version"], as_index=False)
        .agg(
            total_events=("batch_id", "count"),
            avg_actual_qty_g=("actual_qty_g", "mean"),
            avg_standard_qty_g=("standard_qty_g", "mean"),
            total_waste_qty_g=("waste_qty_g", "sum"),
            avg_waste_pct=("waste_pct", "mean"),
        )
    )

    summary["avg_actual_qty_g"] = summary["avg_actual_qty_g"].round(2)
    summary["avg_standard_qty_g"] = summary["avg_standard_qty_g"].round(2)
    summary["total_waste_qty_g"] = summary["total_waste_qty_g"].round(2)
    summary["avg_waste_pct"] = summary["avg_waste_pct"].round(2)

    return summary


def build_plant_summary(curated_df: pd.DataFrame) -> pd.DataFrame:
    if curated_df.empty:
        logger.warning("Curated DataFrame empty; plant summary not built")
        return pd.DataFrame()

    df = curated_df.copy()

    summary = (
        df.groupby(["plant_id"], as_index=False)
        .agg(
            total_events=("batch_id", "count"),
            total_actual_qty_g=("actual_qty_g", "sum"),
            total_standard_qty_g=("standard_qty_g", "sum"),
            total_waste_qty_g=("waste_qty_g", "sum"),
            avg_waste_pct=("waste_pct", "mean"),
            compliant_events=("processing_status", lambda x: (x == "NO_SCD_MATCH").sum()),
            non_compliant_events=("processing_status", lambda x: (x != "NO_SCD_MATCH").sum()),
        )
    )
    summary["total_actual_qty_g"] = summary["total_actual_qty_g"].round(2)
    summary["total_standard_qty_g"] = summary["total_standard_qty_g"].round(2)
    summary["total_waste_qty_g"] = summary["total_waste_qty_g"].round(2)
    summary["avg_waste_pct"] = summary["avg_waste_pct"].round(2)

    return summary.sort_values(by="total_waste_qty_g", ascending=False)



def build_food_summary(curated_df: pd.DataFrame) -> pd.DataFrame:
    if curated_df.empty:
        logger.warning("Curated DataFrame empty; food summary not built")
        return pd.DataFrame()

    df = curated_df.copy()

    summary = (
        df.groupby(["food_name"], as_index=False)
        .agg(
            total_events=("batch_id", "count"),
            total_actual_qty_g=("actual_qty_g", "sum"),
            total_standard_qty_g=("standard_qty_g", "sum"),
            total_waste_qty_g=("waste_qty_g", "sum"),
            avg_waste_pct=("waste_pct", "mean"),
            compliant_events=("processing_status", lambda x: (x == "NO_SCD_MATCH").sum()),
            non_compliant_events=("processing_status", lambda x: (x != "NO_SCD_MATCH").sum()),
        )
    )

    summary["total_actual_qty_g"] = summary["total_actual_qty_g"].round(2)
    summary["total_standard_qty_g"] = summary["total_standard_qty_g"].round(2)
    summary["total_waste_qty_g"] = summary["total_waste_qty_g"].round(2)
    summary["avg_waste_pct"] = summary["avg_waste_pct"].round(2)
    summary["compliance_rate_pct"] = (
            (summary["compliant_events"] / summary["total_events"]) * 100
    ).round(2)

    return summary.sort_values(by="total_waste_qty_g", ascending=False)




def build_gold_outputs() -> []:
    logger.info("Building Gold outputs started")

    curated_df, error_df = materialize_silver_outputs()
    curated_count = len(curated_df)

    logger.info(
        f"Silver materialization summary curated_rows={curated_count} "
        f"error_rows={len(error_df)}"
    )

    recipe_compliance_df = build_recipe_compliance_summary(curated_df)
    kitchen_summary_df = build_plant_summary(curated_df)
    plant_summary_count = len(kitchen_summary_df)
    food_summary_df = build_food_summary(curated_df)
    food_summary_count = len(food_summary_df)

    if not recipe_compliance_df.empty:
        write_dataframe_csv_parquet(
            recipe_compliance_df,
            GOLD_RECIPE_COMPLIANCE_CSV,
            GOLD_RECIPE_COMPLIANCE_PARQUET
        )
    else:
        logger.warning("Recipe compliance Gold summary empty; skipping write")

    if not kitchen_summary_df.empty:
        write_dataframe_csv_parquet(
            kitchen_summary_df,
            GOLD_KITCHEN_SUMMARY_CSV,
            GOLD_KITCHEN_SUMMARY_PARQUET
        )
    else:
        logger.warning("Kitchen Gold summary empty; skipping write")

    if not food_summary_df.empty:
        write_dataframe_csv_parquet(
            food_summary_df,
            GOLD_FOOD_SUMMARY_CSV,
            GOLD_FOOD_SUMMARY_PARQUET
        )
    else:
        logger.warning("Food Gold summary empty; skipping write")

    logger.info("Building Gold outputs completed")
    return plant_summary_count,food_summary_count,curated_count
