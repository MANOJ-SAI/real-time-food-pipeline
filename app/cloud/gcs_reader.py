import json

from google.cloud import storage


# read a jsonl file from GCS and returns a list of dict records
def read_jsonl_from_gcs(bucket_name: str, blob_name: str):
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    try:
        content = blob.download_as_text()
    except FileNotFoundError:
        raise FileNotFoundError(f"GCS object not found: gs://{bucket_name}/{blob_name}")

    records = []
    for line in content.splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records
