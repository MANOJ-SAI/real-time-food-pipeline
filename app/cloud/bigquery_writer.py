import json
from datetime import datetime, timezone

from google.cloud import bigquery


def load_bronze_rows_to_bigquery(project_id: str, dataset_id: str, table_id: str, records: list):
    bronze_rows = [
        {
            "raw_payload": json.dumps(record),
            "received_at": datetime.now(timezone.utc).isoformat()
        }
        for record in records
    ]

    return load_json_rows_to_bigquery(
        project_id=project_id,
        dataset_id=dataset_id,
        table_id=table_id,
        rows=bronze_rows
    )


# Insert JSON rows into BigQuery table using insert_rows_json and returns inserted count and any errors.
def load_json_rows_to_bigquery(project_id: str, dataset_id: str, table_id: str, rows: list):
    if not rows:
        return {"inserted": 0, "errors": []}

    client = bigquery.Client(project=project_id)
    table_ref = f"{project_id}.{dataset_id}.{table_id}"

    errors = client.insert_rows_json(table_ref, rows)

    if errors:
        print(" BigQuery Insert Errors:")
        for err in errors:
            print(err)

    inserted = len(rows) if not errors else max(0, len(rows) - len(errors))

    return {
        "inserted": inserted,
        "errors": errors
    }



def load_silver_curated_rows_to_bigquery(project_id: str, dataset_id: str, table_id: str, records: list):
    return load_json_rows_to_bigquery(
        project_id=project_id,
        dataset_id=dataset_id,
        table_id=table_id,
        rows=records
    )


def load_silver_error_rows_to_bigquery(project_id: str, dataset_id: str, table_id: str, records: list):
    return load_json_rows_to_bigquery(
        project_id=project_id,
        dataset_id=dataset_id,
        table_id=table_id,
        rows=records
    )
