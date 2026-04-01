-- Bronze raw event table (BigQuery version for cloud phase)
CREATE TABLE IF NOT EXISTS `real-time-food-pipeline-1.food_bronze.food_events_raw` (
  raw_payload JSON,
  received_at TIMESTAMP
);