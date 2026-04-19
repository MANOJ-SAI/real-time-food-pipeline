-- Bronze raw event table (BigQuery version for cloud phase)
CREATE TABLE IF NOT EXISTS `food-monitoring-pipeline-dev.food_bronze.food_events_raw` (
  raw_payload STRING,
  received_at TIMESTAMP
);

