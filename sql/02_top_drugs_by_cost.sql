-- 02_top_drugs_by_cost.sql
-- Top 20 drugs by total drug cost, National rows only, 2023.
-- Dialect: DuckDB (verified). See sql/README.md for the PostgreSQL table version.
SELECT
    Brnd_Name AS brand_name,
    Gnrc_Name AS generic_name,
    Tot_Prscrbrs AS prescribers,
    Tot_Clms AS total_claims,
    Tot_30day_Fills AS total_30day_fills,
    Tot_Drug_Cst AS total_drug_cost_usd,
    Tot_Benes AS beneficiaries_drug_pairs,
    Tot_Drug_Cst / Tot_Clms AS cost_per_claim_usd,
    Tot_Drug_Cst / Tot_30day_Fills AS cost_per_30day_fill_usd,
    Tot_Drug_Cst / (SELECT SUM(Tot_Drug_Cst)
                    FROM read_csv('data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv', header = true)
                    WHERE Prscrbr_Geo_Lvl = 'National') AS share_of_total_cost
FROM read_csv('data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv', header = true)
WHERE Prscrbr_Geo_Lvl = 'National'
ORDER BY total_drug_cost_usd DESC
LIMIT 20;
