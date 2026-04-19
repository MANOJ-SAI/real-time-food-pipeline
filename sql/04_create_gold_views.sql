CREATE OR REPLACE VIEW `food-monitoring-pipeline-dev.food_gold.v_food_kpis` AS
SELECT
  COUNT(*) AS total_events,
  COUNTIF(compliance_status = 'COMPLIANT') AS compliant_count,
  COUNTIF(compliance_status = 'NON_COMPLIANT') AS non_compliant_count,
  ROUND(AVG(deviation_pct), 2) AS avg_deviation_pct,
  ROUND(SUM(calories), 2) AS total_calories,
  ROUND(SUM(protein), 2) AS total_protein
FROM `your_project.food_silver.food_events_curated`;


CREATE OR REPLACE VIEW `food-monitoring-pipeline-dev.food_gold.v_kpi_by_plant` AS
SELECT
  plant_id,
  COUNT(*) AS total_events,
  COUNTIF(compliance_status = 'COMPLIANT') AS compliant_count,
  ROUND(AVG(deviation_pct), 2) AS avg_deviation_pct
FROM `food-monitoring-pipeline-dev.food_silver.food_events_curated`
GROUP BY plant_id;


CREATE OR REPLACE VIEW `food-monitoring-pipeline-dev.food_gold.v_kpi_by_food` AS
SELECT
  food_name,
  COUNT(*) AS total_events,
  ROUND(AVG(deviation_pct), 2) AS avg_deviation_pct,
  ROUND(SUM(calories), 2) AS total_calories
FROM `food-monitoring-pipeline-dev.food_silver.food_events_curated`
GROUP BY food_name;

CREATE OR REPLACE VIEW `food-monitoring-pipeline-dev.food_gold.v_kpi_by_shift` AS
SELECT
  shift,
  COUNT(*) AS total_events,
  COUNTIF(compliance_status = 'NON_COMPLIANT') AS issues,
  ROUND(AVG(deviation_pct), 2) AS avg_deviation_pct
FROM `food-monitoring-pipeline-dev.food_silver.food_events_curated`
GROUP BY shift;
