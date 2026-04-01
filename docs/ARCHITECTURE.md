# Architecture

## Local Flow
Producer API -> Local Pub/Sub Queue -> Bronze (JSONL) -> Validation -> SCD Type 2 Lookup -> Silver Curated/Error (Parquet) -> Gold KPI (CSV/Parquet)

## Cloud Flow (Phase 2)
Cloud Scheduler -> Cloud Run -> Pub/Sub -> Cloud Function -> BigQuery Bronze -> BigQuery Silver -> BigQuery Gold -> Looker Studio

## GCS Usage in Cloud Phase
- Store schema files
- Store config files
- Archive bad payloads
- Store replay files
- Optional raw event backup
