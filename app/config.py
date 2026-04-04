import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# BASE PATHS
BASE_DIR = Path(__file__).resolve().parent.parent

# DIM_PATH = Path("configs/recipe_standard_dim_seed.csv")
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = DATA_DIR / "monitoring"

# LOCAL FILE PATHS (existing local MVP)
BRONZE_FILE = DATA_DIR / "bronze" / "food_events_bronze.jsonl"

SILVER_CURATED_JSONL_FILE = DATA_DIR / "silver" / "curated" / "food_events_silver_curated.jsonl"
SILVER_ERROR_JSONL_FILE = DATA_DIR / "silver" / "error" / "food_events_silver_error.jsonl"

PLANT_SUMMARY_CSV = DATA_DIR / "gold" / "kitchen_summary.csv"
FOOD_SUMMARY_CSV = DATA_DIR / "gold" / "food_summary.csv"

RUN_SUMMARY_PATH = REPORTS_DIR / "run_summary.json"
DATA_QUALITY_REPORT_PATH = REPORTS_DIR / "data_quality_report.csv"
ERROR_SUMMARY_PATH = REPORTS_DIR / "error_summary.csv"

# STATIC INPUT FILES / SEEDS
SCHEMA_DIR = BASE_DIR / "app" / "config" / "schema"

FOODS_JSON_PATH = BASE_DIR / "app" / "config" / "foods.json"
RECIPE_STANDARD_DIM_SEED_PATH = BASE_DIR / "app" / "config" / "recipe_standard_dim_seed.csv"

# GCP PROJECT CONFIG
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "")
GCP_REGION = os.getenv("GCP_REGION", "asia-south1")

# PUB/SUB CONFIG
PUBSUB_TOPIC_ID = os.getenv("PUBSUB_TOPIC_ID", "food-waste-events-topic")
PUBSUB_SUBSCRIPTION_ID = os.getenv("PUBSUB_SUBSCRIPTION_ID", "food-waste-events-sub")

# GCS BUCKET CONFIG
GCS_BUCKET_NAME = os.getenv("GCS_BUCKET_NAME", "")

GCS_BRONZE_PREFIX = os.getenv("GCS_BRONZE_PREFIX")
GCS_SILVER_CURATED_PREFIX = os.getenv("GCS_SILVER_CURATED_PREFIX")
GCS_SILVER_ERROR_PREFIX = os.getenv("GCS_SILVER_ERROR_PREFIX")
GCS_GOLD_PREFIX = os.getenv("GCS_GOLD_PREFIX")
GCS_REPORTS_PREFIX = os.getenv("GCS_REPORTS_PREFIX")

# GCS OBJECT PATHS (logical cloud object names)
GCS_BRONZE_OBJECT = f"{GCS_BRONZE_PREFIX}food_events_bronze.jsonl"
GCS_SILVER_CURATED_OBJECT = f"{GCS_SILVER_CURATED_PREFIX}food_events_silver_curated.jsonl"
GCS_SILVER_ERROR_OBJECT = f"{GCS_SILVER_ERROR_PREFIX}food_events_silver_error.jsonl"

GCS_PLANT_SUMMARY_OBJECT = f"{GCS_GOLD_PREFIX}plant_summary.csv"
GCS_FOOD_SUMMARY_OBJECT = f"{GCS_GOLD_PREFIX}food_summary.csv"

GCS_RUN_SUMMARY_OBJECT = f"{GCS_REPORTS_PREFIX}run_summary.json"
GCS_DATA_QUALITY_REPORT_OBJECT = f"{GCS_REPORTS_PREFIX}data_quality_report.csv"
GCS_ERROR_SUMMARY_OBJECT = f"{GCS_REPORTS_PREFIX}error_summary.csv"

# GOOGLE AUTH
GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")

# Only set local credentials if explicitly provided
if GOOGLE_APPLICATION_CREDENTIALS:
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = GOOGLE_APPLICATION_CREDENTIALS

