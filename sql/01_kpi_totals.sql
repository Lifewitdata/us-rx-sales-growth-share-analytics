-- 01_kpi_totals.sql
-- KPI totals for CMS Medicare Part D Prescribers by Geography and Drug, data year 2023.
-- Dialect: DuckDB (verified). The queries are standard SQL; in PostgreSQL, load the
-- CSV into a table named partd_geo_2023 first (see sql/README.md) and replace
-- read_csv(...) with partd_geo_2023.
-- IMPORTANT: use National rows only for the headline totals. State rows are a
-- different grain of the same data and must NOT be added to National rows.
-- Tot_Benes summed across drugs counts the same beneficiary once per drug,
-- so it is a beneficiary-drug pair count, not a count of unique patients.
SELECT
    COUNT(*) AS rows_national,
    COUNT(DISTINCT Brnd_Name) AS unique_brand_names,
    COUNT(DISTINCT Gnrc_Name) AS unique_generic_names,
    SUM(Tot_Drug_Cst) AS total_drug_cost_usd,
    SUM(Tot_Clms) AS total_claims,
    SUM(Tot_30day_Fills) AS total_30day_fills,
    SUM(Tot_Benes) AS total_benes_drug_pairs,
    SUM(Tot_Drug_Cst) / SUM(Tot_Clms) AS cost_per_claim_usd,
    SUM(Tot_Drug_Cst) / SUM(Tot_30day_Fills) AS cost_per_30day_fill_usd
FROM read_csv('data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv', header = true)
WHERE Prscrbr_Geo_Lvl = 'National';
