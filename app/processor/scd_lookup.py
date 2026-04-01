from pathlib import Path

import pandas as pd

from app.common.logger import get_logger

DIM_PATH = Path("configs/recipe_standard_dim_seed.csv")
logger = get_logger("scd_lookup")


def load_recipe_dimension() -> pd.DataFrame:
    logger.info("load the recipe standard dimension seed csv file")
    df = pd.read_csv(DIM_PATH)
    df["valid_from"] = pd.to_datetime(df["valid_from"])
    df["valid_to"] = pd.to_datetime(df["valid_to"])
    return df


def get_applicable_standard(food_name: str, ingredient_name: str, event_timestamp: str):
    df = load_recipe_dimension()
    event_ts = pd.to_datetime(event_timestamp).tz_localize(None)

    filtered = df[
        (df["food_name"] == food_name) &
        (df["ingredient_name"] == ingredient_name) &
        (df["valid_from"] <= event_ts) &
        (df["valid_to"] >= event_ts)
        ]

    if filtered.empty:
        return None

    row = filtered.iloc[0]
    logger.info("scd_lookup is completed")

    return {
        "recipe_sk": int(row["recipe_sk"]),
        "std_qty_g": float(row["std_qty_g"]),
        "valid_from": str(row["valid_from"]),
        "valid_to": str(row["valid_to"]),
        "is_current": str(row["is_current"])
    }
