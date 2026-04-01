from app.common.constants import ALLOWED_PLANTS, ALLOWED_SHIFTS
from app.common.logger import get_logger
from app.processor.schemas import load_required_fields

logger = get_logger("event generator")


def validate_event(event: dict) -> tuple[bool, list[str]]:
    logger.info(f"Validating event batch_id={event.get('batch_id')}")
    errors = []
    fields = load_required_fields()

    for field in fields["required_fields"]:
        if field not in event or event[field] in [None, ""]:
            errors.append(f"Missing required field: {field}")

    if "actual_qty_g" in event:
        try:
            if float(event["actual_qty_g"]) <= 0:
                errors.append("actual_qty_g must be greater than 0")
        except(ValueError, TypeError):
            errors.append("actual_qty_g must be numeric")

    if "calories" in event:
        try:
            float(event["calories"])
        except(ValueError, TypeError):
            errors.append("calories must be numeric")

    if "protein" in event:
        try:
            float(event["protein"])
        except(ValueError, TypeError):
            errors.append("protein must be numeric")

    if event.get("plant_id") and event.get("plant_id") not in ALLOWED_PLANTS:
        errors.append(f"Invalid plant_id: {event['plant_id']}")

    if event.get("shift") and event.get("shift") not in ALLOWED_SHIFTS:
        errors.append(f"Invalid shift: {event['shift']}")

    return len(errors) == 0, errors
