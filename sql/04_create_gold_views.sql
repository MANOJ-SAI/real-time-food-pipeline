CREATE OR REPLACE VIEW `food-monitoring-pipeline-dev.food_gold.v_food_kpis` AS
SELECT
  COUNT(*) AS total_events,
  COUNTIF(compliance_status = 'COMPLIANT') AS compliant_count,
  COUNTIF(compliance_status = 'NON_COMPLIANT') AS non_compliant_count,
  ROUND(AVG(deviation_pct), 2) AS avg_deviation_pct,
  ROUND(SUM(calories), 2) AS total_calories,
  ROUND(SUM(protein), 2) AS total_protein
FROM `your_project.food_silver.food_events_curated`;
