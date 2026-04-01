# Real-Time Food Production & Nutrient Monitoring Pipeline on GCP

## Project Summary
A streaming-first, production-style Data Engineering project that simulates real-time food production events and processes them using Medallion Architecture (Bronze/Silver/Gold) and SCD Type 2 for historical recipe tracking.

## Technologies
- Google Cloud Platform (GCP)
- BigQuery
- Cloud Storage (GCS)
- Cloud Run
- Cloud Functions
- Pub/Sub
- Python
- SQL
- JSON / CSV / Parquet
- Git / GitHub

## Data Engineering Concepts
- Real-time streaming pipeline
- Event-driven architecture
- ETL / ELT hybrid pattern
- Medallion Architecture
- SCD Type 2
- Data quality validation
- Error segregation
- Gold KPI modeling

## Local Flow
Producer API -> Local Queue -> Bronze -> Validation -> SCD -> Silver -> Gold

## Cloud Flow (Next Phase)
Cloud Scheduler -> Cloud Run -> Pub/Sub -> Cloud Function -> BigQuery -> Looker Studio
