from pathlib import Path

import pandas as pd

from app.common.logger import get_logger
from config.settings import RECIPE_SCD_FILE

DIM_PATH = Path("configs/recipe_standard_dim_seed.csv")
logger = get_logger("scd_lookup")


def load_recipe_scd() -> pd.DataFrame:
    logger.info(f"Loading recipe SCD reference from {RECIPE_SCD_FILE}")

    df = pd.read_csv(RECIPE_SCD_FILE)

    df["effective_from"] = pd.to_datetime(df["effective_from"])
    df["effective_to"] = pd.to_datetime(df["effective_to"])

    logger.info(f"Loaded {len(df)} recipe SCD rows")
    return df


def get_standard_recipe(food_name: str, ingredient_name: str, event_timestamp: str,
                        recipe_df: pd.DataFrame) -> dict | None:
    logger.info(f"SCD lookup started food={food_name} ingredient={ingredient_name} event_ts={event_timestamp}")

    event_ts = pd.to_datetime(event_timestamp).tz_localize(None)

    matched = recipe_df[
        (recipe_df["food_name"] == food_name) &
        (recipe_df["ingredient_name"] == ingredient_name) &
        (recipe_df["effective_from"] <= event_ts) &
        (recipe_df["effective_to"] > event_ts)
        ]

    if matched.empty:
        logger.warning(f"No SCD match found food={food_name} ingredient={ingredient_name}")
        return None

    row = matched.iloc[0].to_dict()

    logger.info(
        f"SCD lookup success food={food_name} ingredient={ingredient_name} standard_qty_g={row['standard_qty_g']} version={row['recipe_version']}")

    return row
