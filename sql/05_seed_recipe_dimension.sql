CREATE TABLE IF NOT EXISTS `food-monitoring-pipeline-dev.food_silver.recipe_standard_dim` (
  recipe_sk INT64,
  food_name STRING,
  ingredient_name STRING,
  std_qty_g FLOAT64,
  valid_from TIMESTAMP,
  valid_to TIMESTAMP,
  is_current BOOL
);
