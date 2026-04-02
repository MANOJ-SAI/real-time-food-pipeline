from app.common.logger import get_logger

logger = get_logger("Transformer")


# Turns raw events into analytical records.
def transform_event(event: dict, scd_record: dict | None) -> dict:
    batch_id = event["batch_id"]
    logger.info(f"Transforming event batch_id={batch_id}")

    if scd_record is None:
        transformed = {
            **event,
            "standard_qty_g": None,
            "waste_qty_g": None,
            "waste_pct": None,
            "recipe_version": None,
            "processing_status": "NO_SCD_MATCH"
        }
        logger.warning(f"No SCD record available batch_id={batch_id}")
        return transformed

    standard_qty_g = float(scd_record["standard_qty_g"])
    actual_qty_g = float(event["actual_qty_g"])

    waste_qty_g = max(actual_qty_g - standard_qty_g, 0.0)
    waste_pct = round((waste_qty_g / standard_qty_g) * 100, 2) if standard_qty_g > 0 else None

    transformed = {
        **event,
        "standard_qty_g": standard_qty_g,
        "waste_qty_g": waste_qty_g,
        "waste_pct": waste_pct,
        "recipe_version": int(scd_record["recipe_version"]),
        "processing_status": "SUCCESS"
    }

    logger.info(
        f"Transformation success batch_id={batch_id} "
        f"standard_qty_g={standard_qty_g} waste_qty_g={waste_qty_g}"
    )

    return transformed
