from app.processor.scd_lookup import get_applicable_standard
from app.common.logger import get_logger

logger = get_logger("Transformer")

# Turns raw events into analytical records.
def transform_event(event: dict) -> tuple[dict, bool]:
    logger.info("Processing Transformations")

    standard = get_applicable_standard(
        food_name=event["food_name"],
        ingredient_name=event["ingredient_name"],
        event_timestamp=event["event_timestamp"]
    )

    if not standard:
        event["event_reason"] = "No SCD standard found"
        return event, False

    std_qty = standard["std_qty_g"]
    actual_qty = float(event["actual_qty_g"])

    deviation_qty = round(actual_qty - std_qty, 2)
    deviation_pct = round((deviation_qty - std_qty) * 100, 2) if std_qty and deviation_qty!=0.0 else 0.0

    event["recipe_sk"] = standard["recipe_sk"] # recipe surrogate key
    event["std_qty_g"] = std_qty                # standard quantity
    event["deviation_qty_g"] = deviation_qty    # deviation quantity
    event["deviation_pct"] = deviation_pct      # deviation percentage
    event["compliance_status"] = "COMPLIANT" if abs(deviation_pct) <= 5 else "NON_COMPLIANT" # compliance status
    return event, True
