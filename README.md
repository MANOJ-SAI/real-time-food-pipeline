# Real-Time Food Quality Monitoring Pipeline

## Project Overview

This project is an **end-to-end real-time data engineering pipeline** built on Google Cloud that simulates a food production monitoring system.

It ingests food preparation events, validates them, compares actual ingredient usage against standard recipes using **Slowly Changing Dimension (SCD Type 2)** logic, and generates real-time KPIs for quality monitoring.

---

## Problem Statement

In large-scale food production systems (e.g., factories, cloud kitchens), maintaining **consistent recipe quality** is critical.

Challenges:

* Ingredient quantities may vary across batches
* Recipe standards change over time
* Data arrives continuously and needs validation
* Business teams need real-time insights

**Note:** This pipeline solves these problems using a **streaming + cloud-native architecture**.

---

## Technologies, Tools & Languages

### Programming Languages

* Python (Core pipeline development)
* SQL (BigQuery transformations & analytics)

---

### Google Cloud Services

* **Google Cloud Storage (GCS)** → Data ingestion layer (JSONL files)
* **Pub/Sub** → Event-driven messaging system
* **Cloud Run** → Serverless compute for processing pipeline
* **BigQuery** → Data warehouse for Bronze, Silver, Gold layers

---

### Data Engineering Concepts

* Medallion Architecture (Bronze → Silver → Gold)
* SCD Type 2 (Slowly Changing Dimensions)
* Event-driven architecture
* Data validation & error handling
* Schema enforcement
* Real-time / near real-time processing

---

### Data Processing & Libraries

* pandas → Data transformation & processing
* json → Event parsing
* logging → Pipeline observability

---

### Visualization

* **Google Looker Studio** → Dashboard & reporting
* (Optional) Streamlit → Custom dashboard UI

---

### DevOps & Deployment

* Docker → Containerization
* Google Cloud Run → Deployment
* gcloud CLI → Infrastructure management

---

### Testing

* Unit testing using Python test modules
* Validation testing for schema & transformations

---

### Data Formats

* JSON / JSONL → Event data
* CSV / Parquet → Analytical outputs


## Architecture Overview

```
Event Generator (Simulator)
        ↓
Google Cloud Storage (JSONL files)
        ↓
Pub/Sub (Event Trigger)
        ↓
Cloud Run (Processing Layer)
        ↓
BigQuery
 ├── Bronze  → Raw ingestion
 ├── Silver  → Cleaned + validated + enriched
 └── Gold    → Aggregated KPIs
        ↓
Dashboard (Visualization)
```

---

## Detailed Workflow

### 1. Event Generation

* Simulated using `local_simulator/main.py`
* Generates:

    * Valid events
    * Invalid events (for testing error handling)

Each event contains:

* food_name, ingredient_name
* actual_qty_g
* calories, protein
* timestamp, plant, shift

---

### 2. Data Ingestion (GCS → Pub/Sub)

* Events are stored as `.jsonl` files in GCS
* Upload triggers Pub/Sub message:

```json
{
  "bucket": "real-time-food-pipeline-dev",
  "name": "bronze/food_events_bronze.jsonl"
}
```

---

### 3. Processing Layer (Cloud Run)

Cloud Run service (`/pubsub/push`) performs:

#### Step 1: Read Data

* Reads JSONL file from GCS

#### Step 2: Bronze Load

* Stores raw events into BigQuery
* No transformation (immutable layer)

#### Step 3: Validation

* Checks required fields using schema
* Invalid records → Silver Error table

#### Step 4: SCD Type 2 Lookup

* Matches event with correct recipe version based on timestamp
* Uses `recipe_standard_dim` table

#### Step 5: Transformation

* Calculates:

    * deviation_qty_g
    * deviation_pct
    * compliance_status

#### Step 6: Silver Load

* Stores processed records in curated table

---

### 4. Data Modeling (BigQuery)

#### 🥉 Bronze Layer

* Raw JSON events
* Used for audit and replay

#### 🥈 Silver Layer

* Cleaned + validated data
* Enriched with:

    * recipe standard
    * deviation metrics
    * compliance flag

#### 🥇 Gold Layer

* KPI view:

    * total_events
    * compliant_count
    * non_compliant_count
    * avg_deviation_pct
    * nutrition metrics

---

## Cloud Setup & Deployment

### 1. BigQuery Setup

Run SQL scripts:

```bash
sql/01_create_datasets.sql
sql/02_create_bronze_tables.sql
sql/03_create_silver_tables.sql
sql/04_create_gold_views.sql
sql/05_seed_recipe_dimension.sql
```

---

### 2. Pub/Sub Setup

```bash
gcloud pubsub topics create food-events-topic-v2
```

```bash
gcloud pubsub subscriptions create food-events-sub-v2 \
  --topic=food-events-topic-v2 \
  --push-endpoint=https://<CLOUD_RUN_URL>/pubsub/push
```

---

### 3. Deploy Cloud Run

```bash
gcloud run deploy real-time-food-pipeline-service \
  --source . \
  --region asia-south1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars \
GCP_PROJECT_ID=food-monitoring-pipeline-dev,\
BQ_BRONZE_DATASET=food_bronze,\
BQ_BRONZE_TABLE=food_events_raw,\
BQ_SILVER_DATASET=food_silver,\
BQ_SILVER_CURATED_TABLE=food_events_curated,\
BQ_SILVER_ERROR_TABLE=food_events_error
```

---

### 4. Trigger Pipeline

```bash
gcloud pubsub topics publish projects/food-monitoring-pipeline-dev/topics/food-events-topic-v2 \
--message='{"bucket":"real-time-food-pipeline-dev","name":"bronze/food_events_bronze.jsonl"}'
```

---

## Dashboard & Visualization

### Using Google Looker Studio

Steps:

1. Connect to BigQuery
2. Select:

   ```
   food_gold.v_food_kpis
   ```
3. Create:

    * KPI cards
    * Bar chart (calories by food)
    * Pie chart (shift distribution)

---

## Running Locally

```bash
python -m app.local_simulator.main
```

Outputs:

* `/data/bronze`
* `/data/silver`
* `/data/gold`

---

## Key Concepts Demonstrated

* Real-time data ingestion (Pub/Sub)
* Event-driven architecture
* SCD Type 2 implementation
* Data validation pipelines
* Medallion architecture (Bronze/Silver/Gold)
* Cloud-native processing (GCS + Cloud Run + BigQuery)

---

## Common Issues & Fixes

### Missing schema file

* Ensure `config/schema` is copied in Docker

### Timestamp overflow

* Replace extreme dates (e.g., 9999-12-31)

### No KPI data

* Check Silver table population

---

## Future Improvements

* Replace Python transformations with BigQuery SQL (ELT)
* Add partitioning & clustering
* Real-time streaming (Dataflow)
* Monitoring & alerting
* CI/CD pipeline

---
