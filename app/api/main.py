import base64
import json
import logging
import os

from flask import Flask, request, jsonify

from app.cloud.bigquery_writer import (
    load_bronze_rows_to_bigquery,
    load_silver_curated_rows_to_bigquery,
    load_silver_error_rows_to_bigquery
)
from app.cloud.gcs_reader import read_jsonl_from_gcs
from app.config import GCP_PROJECT_ID
from app.processor.cloud_processor import process_event_for_cloud
from app.processor.scd_lookup import load_recipe_scd

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

BRONZE_DATASET = os.getenv("BQ_BRONZE_DATASET")
BRONZE_TABLE = os.getenv("BQ_BRONZE_TABLE")
SILVER_DATASET=os.getenv("BQ_SILVER_DATASET")
SILVER_CURATED_TABLE=os.getenv("BQ_SILVER_CURATED_TABLE")
SILVER_ERROR_TABLE=os.getenv("BQ_SILVER_ERROR_TABLE")


@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "service": "real-time-food-pipeline",
        "status": "ok"
    }), 200


@app.route("/pubsub/push", methods=["POST"])
def pubsub_push():
    """
    Expected Pub/Sub push payload:
    {
      "message": {
        "data": "base64-encoded-json",
        "messageId": "...",
        "publishTime": "..."
      },
      "subscription": "..."
    }

    Decoded data example:
    {
      "bucket": "your-bucket-name",
      "name": "bronze/food_events_20260403_120000.jsonl"
    }
    """
    envelope = request.get_json(silent=True)

    if not envelope:
        return jsonify({"error": "No Pub/Sub message received"}), 400

    if "message" not in envelope:
        return jsonify({"error": "Invalid Pub/Sub message format"}), 400

    pubsub_message = envelope["message"]

    if "data" not in pubsub_message:
        return jsonify({"error": "No data field in Pub/Sub message"}), 400

    try:
        decoded_data = base64.b64decode(pubsub_message["data"]).decode("utf-8")
        logging.info(f"Decoded Pub/Sub data: {decoded_data}")

        try:
            payload = json.loads(decoded_data)
        except json.JSONDecodeError as e:
            logging.exception("Failed to parse Pub/Sub message as JSON")
            return jsonify({
                "status": "error",
                "message": "Invalid JSON in Pub/Sub message",
                "decoded_data": decoded_data,
                "details": str(e)
            }), 400
    
        bucket = payload.get("bucket")
        file_name = payload.get("name")

        logging.info(f"Received Pub/Sub event for bucket={bucket}, file={file_name}")

        if not bucket or not file_name:
            return jsonify({"error": "Missing bucket or file name"}), 400

        # 1) Read JSONL records from GCS
        records = read_jsonl_from_gcs(bucket, file_name)
        logging.info(f"Read {len(records)} records from gs://{bucket}/{file_name}")

        # 2) Load raw records into BigQuery Bronze
        bronze_result = load_bronze_rows_to_bigquery(
            project_id=GCP_PROJECT_ID,
            dataset_id=BRONZE_DATASET,
            table_id=BRONZE_TABLE,
            records=records
        )

        logging.info(f"Bronze load result: {bronze_result}")

        # 3) Load SCD reference
        recipe_df = load_recipe_scd()

        # 4) Process into Silver
        curated_rows = []
        error_rows = []

        for record in records:
            result = process_event_for_cloud(record, recipe_df)

            if result["status"] == "success":
                curated_rows.append(result["curated_record"])
            else:
                error_rows.append(result["error_record"])

        # 5) Insert Silver curated
        print(SILVER_DATASET,SILVER_CURATED_TABLE)
        curated_result = load_silver_curated_rows_to_bigquery(
            project_id=GCP_PROJECT_ID,
            dataset_id=SILVER_DATASET,
            table_id=SILVER_CURATED_TABLE,
            records=curated_rows
        )

        # 6) Insert Silver error
        print(SILVER_DATASET,SILVER_ERROR_TABLE)
        error_result = load_silver_error_rows_to_bigquery(
            project_id=GCP_PROJECT_ID,
            dataset_id=SILVER_DATASET,
            table_id=SILVER_ERROR_TABLE,
            records=error_rows
        )

        logging.info(f"Silver curated load result: {curated_result}")
        logging.info(f"Silver error load result: {error_result}")

        return jsonify({
            "status": "success",
            "bucket": bucket,
            "file": file_name,
            "records_read": len(records),
            "bronze_result": bronze_result,
            "silver_curated_result": curated_result,
            "silver_error_result": error_result
        }), 200

    except Exception as e:
        logging.exception("Error processing Pub/Sub push message")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
