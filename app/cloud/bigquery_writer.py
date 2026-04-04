from google.cloud import bigquery


def load_json_rows_to_bigquery(project_id: str, dataset_id: str, table_id: str, rows: list):
    """
    Insert JSON rows into BigQuery table using insert_rows_json.
    Returns inserted count and any errors.
    """
    if not rows:
        return {"inserted": 0, "errors": []}

    client = bigquery.Client(project=project_id)
    table_ref = f"{project_id}.{dataset_id}.{table_id}"

    errors = client.insert_rows_json(table_ref, rows)

    inserted = len(rows) if not errors else max(0, len(rows) - len(errors))

    return {
        "inserted": inserted,
        "errors": errors
    }