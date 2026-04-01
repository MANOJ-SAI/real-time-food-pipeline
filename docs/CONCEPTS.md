# Data Engineering Concepts Used

## 1. ETL
Extract -> Transform -> Load
Used when events are validated and enriched before being stored in Silver curated.

## 2. ELT
Extract -> Load -> Transform
Used when raw events are first stored in Bronze before validation/transformation.

## 3. SCD Type 2
Historical dimension management using:
- surrogate key (recipe_sk)
- valid_from
- valid_to
- is_current

## 4. Medallion Architecture
- Bronze = raw landing
- Silver = curated + error segregation
- Gold = KPI-ready analytics
