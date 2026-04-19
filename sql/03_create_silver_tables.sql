-- Silver curated table
CREATE TABLE IF NOT EXISTS `food-monitoring-pipeline-dev.food_silver.food_events_curated` (
  event_id STRING,
  batch_id STRING,
  food_name STRING,
  ingredient_name STRING,
  actual_qty_g FLOAT64,
  calories FLOAT64,
  protein FLOAT64,
  plant_id STRING,
  shift STRING,
  event_timestamp TIMESTAMP,
  recipe_sk INT64,
  std_qty_g FLOAT64,
  deviation_qty_g FLOAT64,
  deviation_pct FLOAT64,
  compliance_status STRING,
  ingested_at TIMESTAMP,
  pipeline_version STRING
);

-- Silver error table
CREATE TABLE IF NOT EXISTS `food-monitoring-pipeline-dev.food_silver.food_events_error` (
  raw_payload STRING,
  error_reason STRING,
  ingested_at TIMESTAMP,
  pipeline_version STRING
);
