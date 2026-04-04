from pathlib import Path

from google.cloud import storage

from app.common.logger import get_logger
from app.config import (
    GCS_BUCKET_NAME,
    FOOD_SUMMARY_CSV,
    PLANT_SUMMARY_CSV,
    GCS_RUN_SUMMARY_OBJECT,
    GCS_DATA_QUALITY_REPORT_OBJECT,
    GCS_ERROR_SUMMARY_OBJECT,
    GCS_SILVER_ERROR_OBJECT,
    GCS_SILVER_CURATED_OBJECT,
    BRONZE_FILE,
    SILVER_CURATED_JSONL_FILE,
    SILVER_ERROR_JSONL_FILE,
    RUN_SUMMARY_PATH,
    DATA_QUALITY_REPORT_PATH,
    ERROR_SUMMARY_PATH,
    GCS_PLANT_SUMMARY_OBJECT,
    GCS_FOOD_SUMMARY_OBJECT,
    GCS_BRONZE_PREFIX,
)

logger = get_logger("GCS Uploader")


def upload_file_to_gcs(local_file_path: Path, destination_blob_name: str) -> bool:
    try:
        if not local_file_path.exists():
            logger.warning(f"Local file not found, skipping upload: {local_file_path}")
            return False

        client = storage.Client()
        bucket = client.bucket(GCS_BUCKET_NAME)
        blob = bucket.blob(destination_blob_name)

        blob.upload_from_filename(str(local_file_path))

        logger.info(
            f"Uploaded to GCS bucket={GCS_BUCKET_NAME} "
            f"source={local_file_path} destination={destination_blob_name}"
        )
        return True

    except Exception as e:
        logger.exception(
            f"Failed to upload file to GCS source={local_file_path} "
            f"destination={destination_blob_name} error={e}"
        )
        return False


def upload_pipeline_outputs_to_gcs():
    uploaded_count = 0

    upload_targets = [
        (BRONZE_FILE, f"{GCS_BRONZE_PREFIX}{BRONZE_FILE.name}"),
        (SILVER_CURATED_JSONL_FILE, f"{GCS_SILVER_CURATED_OBJECT}"),
        (SILVER_ERROR_JSONL_FILE, f"{GCS_SILVER_ERROR_OBJECT}"),
        (PLANT_SUMMARY_CSV, f"{GCS_PLANT_SUMMARY_OBJECT}"),
        (FOOD_SUMMARY_CSV, f"{GCS_FOOD_SUMMARY_OBJECT}"),
        (RUN_SUMMARY_PATH, f"{GCS_RUN_SUMMARY_OBJECT}"),
        (DATA_QUALITY_REPORT_PATH, f"{GCS_DATA_QUALITY_REPORT_OBJECT}"),
        (ERROR_SUMMARY_PATH, f"{GCS_ERROR_SUMMARY_OBJECT}"),
    ]

    for local_path, gcs_path in upload_targets:
        success = upload_file_to_gcs(local_path, gcs_path)
        if success:
            uploaded_count += 1

    logger.info(f"Total uploaded pipeline files to GCS: {uploaded_count}")
    return uploaded_count
