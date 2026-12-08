-- 04_state_share.sql
-- State share and cost efficiency, State rows only, 2023.
-- One row per state (50 states + DC + territories). State rows must NOT be added
-- to National rows. Tot_Benes summed across drugs is a beneficiary-drug pair
-- count, not unique patients, so cost_per_bene is a ratio of sums, not a
-- per-patient cost.
-- Dialect: DuckDB (verified). See sql/README.md for the PostgreSQL table version.
SELECT
    Prscrbr_Geo_Desc AS state,
    COUNT(*) AS rows,
    SUM(Tot_Drug_Cst) AS total_drug_cost_usd,
    SUM(Tot_Clms) AS total_claims,
    SUM(Tot_30day_Fills) AS total_30day_fills,
    SUM(Tot_Drug_Cst) / SUM(Tot_Clms) AS cost_per_claim_usd,
    SUM(Tot_Drug_Cst) / SUM(Tot_30day_Fills) AS cost_per_30day_fill_usd,
    SUM(Tot_Drug_Cst) / SUM(Tot_Benes) AS cost_per_bene_drug_pair_usd,
    SUM(Tot_Drug_Cst) / (SELECT SUM(Tot_Drug_Cst)
                         FROM read_csv('data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv', header = true)
                         WHERE Prscrbr_Geo_Lvl = 'National') AS share_of_national_cost
FROM read_csv('data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv', header = true)
WHERE Prscrbr_Geo_Lvl = 'State'
GROUP BY state
ORDER BY total_drug_cost_usd DESC;
