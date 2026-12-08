-- 05_growth_2022_2023.sql
-- Year-on-year growth, 2022 -> 2023, National rows only, joined by Brnd_Name.
-- The join is by Brnd_Name on purpose: a few drugs change their Gnrc_Name
-- spelling between years (e.g. Calquence), so a Brnd_Name + Gnrc_Name join
-- would split one drug into two and show a false -94% / +683% move.
-- A drug present in only one year has no growth rate (NULL), not 0%.
-- Dialect: DuckDB (verified). See sql/README.md for the PostgreSQL table version.
WITH c22 AS (
    SELECT Brnd_Name, SUM(Tot_Drug_Cst) AS cost_2022, SUM(Tot_Clms) AS claims_2022
    FROM read_csv('data/raw/MUP_DPR_RY24_P04_V10_DY22_Geo.csv', header = true)
    WHERE Prscrbr_Geo_Lvl = 'National'
    GROUP BY Brnd_Name
),
c23 AS (
    SELECT Brnd_Name, SUM(Tot_Drug_Cst) AS cost_2023, SUM(Tot_Clms) AS claims_2023
    FROM read_csv('data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv', header = true)
    WHERE Prscrbr_Geo_Lvl = 'National'
    GROUP BY Brnd_Name
)
SELECT
    COALESCE(c22.Brnd_Name, c23.Brnd_Name) AS brand_name,
    COALESCE(c22.cost_2022, 0) AS cost_2022_usd,
    COALESCE(c23.cost_2023, 0) AS cost_2023_usd,
    COALESCE(c23.cost_2023, 0) - COALESCE(c22.cost_2022, 0) AS cost_change_usd,
    CASE WHEN c22.cost_2022 > 0
         THEN c23.cost_2023 / c22.cost_2022 - 1
         ELSE NULL END AS cost_growth_pct
FROM c22
FULL OUTER JOIN c23 ON c22.Brnd_Name = c23.Brnd_Name
ORDER BY cost_change_usd DESC;
