from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"
REFERENCE_DIR = DATA_DIR / "reference"

BRONZE_DIR = DATA_DIR / "bronze"

SILVER_DIR = DATA_DIR / "silver"
SILVER_CURATED_DIR = SILVER_DIR / "curated"
SILVER_ERROR_DIR = SILVER_DIR / "error"

GOLD_DIR = DATA_DIR / "gold"

LOG_DIR = BASE_DIR / "logs"

BRONZE_FILE = BRONZE_DIR / "food_events_bronze.jsonl"

SILVER_CURATED_JSONL_FILE = SILVER_CURATED_DIR / "food_events_silver_curated.jsonl"
SILVER_CURATED_CSV_FILE = SILVER_CURATED_DIR / "food_events_silver_curated.csv"
SILVER_CURATED_PARQUET_FILE = SILVER_CURATED_DIR / "food_events_silver_curated.parquet"

SILVER_ERROR_JSONL_FILE = SILVER_ERROR_DIR / "food_events_silver_error.jsonl"
SILVER_ERROR_CSV_FILE = SILVER_ERROR_DIR / "food_events_silver_error.csv"
SILVER_ERROR_PARQUET_FILE = SILVER_ERROR_DIR / "food_events_silver_error.parquet"

GOLD_RECIPE_COMPLIANCE_CSV = GOLD_DIR / "recipe_compliance_summary.csv"
GOLD_RECIPE_COMPLIANCE_PARQUET = GOLD_DIR / "recipe_compliance_summary.parquet"

GOLD_KITCHEN_SUMMARY_CSV = GOLD_DIR / "kitchen_summary.csv"
GOLD_KITCHEN_SUMMARY_PARQUET = GOLD_DIR / "kitchen_summary.parquet"

GOLD_FOOD_SUMMARY_CSV = GOLD_DIR / "food_summary.csv"
GOLD_FOOD_SUMMARY_PARQUET = GOLD_DIR / "food_summary.parquet"

LOG_FILE = LOG_DIR / "pipeline.log"

MONITORING_DIR = DATA_DIR / "monitoring"

RUN_SUMMARY_PATH = MONITORING_DIR / "run_summary.json"
DATA_QUALITY_REPORT_PATH = MONITORING_DIR / "data_quality_report.csv"
ERROR_SUMMARY_PATH = MONITORING_DIR / "error_summary.csv"
RECIPE_STANDARD_DIM_SEED_PATH = BASE_DIR / "app" / "config" / "recipe_standard_dim_seed.csv"
RECIPE_SCD_FILE = RECIPE_STANDARD_DIM_SEED_PATH
