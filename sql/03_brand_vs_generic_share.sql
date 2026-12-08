-- 03_brand_vs_generic_share.sql
-- Brand vs generic share, National rows only, 2023.
-- Brand is a PROXY, not a CMS flag: a row is called Brand when Brnd_Name differs
-- from Gnrc_Name, and Generic when the two names are the same.
-- (e.g. Eliquis / Apixaban = Brand; Atorvastatin Calcium / Atorvastatin Calcium = Generic.)
-- Dialect: DuckDB (verified). See sql/README.md for the PostgreSQL table version.
SELECT
    CASE WHEN lower(trim(Brnd_Name)) <> lower(trim(Gnrc_Name)) THEN 'Brand' ELSE 'Generic' END AS brand_label,
    COUNT(*) AS rows,
    SUM(Tot_Drug_Cst) AS total_drug_cost_usd,
    SUM(Tot_Clms) AS total_claims,
    SUM(Tot_30day_Fills) AS total_30day_fills,
    SUM(Tot_Drug_Cst) / SUM(Tot_Clms) AS cost_per_claim_usd
FROM read_csv('data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv', header = true)
WHERE Prscrbr_Geo_Lvl = 'National'
GROUP BY brand_label
ORDER BY total_drug_cost_usd DESC;
