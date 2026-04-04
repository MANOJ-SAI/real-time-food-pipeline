import base64
import json
import logging

from flask import Flask, request, jsonify

from app.cloud.bigquery_writer import load_json_rows_to_bigquery
from app.cloud.gcs_reader import read_jsonl_from_gcs

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)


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
        payload = json.loads(decoded_data)

        bucket = payload.get("bucket")
        file_name = payload.get("name")

        logging.info(f"Received Pub/Sub event for bucket={bucket}, file={file_name}")

        if not bucket or not file_name:
            return jsonify({"error": "Missing bucket or file name"}), 400

        # 1) Read JSONL records from GCS
        records = read_jsonl_from_gcs(bucket, file_name)
        logging.info(f"Read {len(records)} records from gs://{bucket}/{file_name}")

        # 2) Load raw records into BigQuery Bronze
        bronze_result = load_json_rows_to_bigquery(
            project_id=GCP_PROJECT_ID,
            dataset_id=BRONZE_DATASET,
            table_id=BRONZE_TABLE,
            rows=records
        )

        logging.info(f"Bronze load result: {bronze_result}")

        return jsonify({
            "status": "success",
            "bucket": bucket,
            "file": file_name,
            "records_read": len(records),
            "bronze_result": bronze_result
        }), 200

    except Exception as e:
        logging.exception("Error processing Pub/Sub push message")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
