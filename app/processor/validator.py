from app.common.constants import ALLOWED_PLANTS, ALLOWED_SHIFTS
from app.common.logger import get_logger
from app.processor.schemas import load_required_fields

logger = get_logger("Validator")


def validate_event(event: dict) -> tuple[bool, list[str]]:
    logger.info(f"Validating event batch_id={event.get('batch_id')}")
    errors = []
    fields = load_required_fields()

    # Required field validation
    for field in fields["required_fields"]:
        if field not in event or event[field] in [None, ""]:
            errors.append(f"Missing required field: {field}")

    # actual_qty_g must be numeric and > 0
    if "actual_qty_g" in event:
        try:
            if float(event["actual_qty_g"]) <= 0:
                errors.append("actual_qty_g must be greater than 0")
        except (ValueError, TypeError):
            errors.append("actual_qty_g must be numeric")

    # Nutrient numeric validation (match current generator fields)
    numeric_fields = ["calories", "protein_g", "fat_g", "carbs_g"]
    for field in numeric_fields:
        if field in event and event[field] not in [None, ""]:
            try:
                float(event[field])
            except (ValueError, TypeError):
                errors.append(f"{field} must be numeric")

    # plant_id validation
    if event.get("plant_id") and event.get("plant_id") not in ALLOWED_PLANTS:
        errors.append(f"Invalid plant_id: {event['plant_id']}")

    # shift validation
    if event.get("shift") and event.get("shift") not in ALLOWED_SHIFTS:
        errors.append(f"Invalid shift: {event['shift']}")
    logger.info(f"Validating event batch_id={event.get('batch_id')} is done and{errors}")
    return len(errors) == 0, errors
