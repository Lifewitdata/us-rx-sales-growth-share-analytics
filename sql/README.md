# SQL

All queries are written in standard SQL and were **verified in DuckDB** against the
downloaded CSV files in this repo (see `tests/test_headlines.py`).

## Dialect

- **DuckDB (verified):** each file reads the CSV directly with
  `read_csv('data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv', header = true)`.
  Run from the project folder, e.g. `duckdb -c ".read sql/01_kpi_totals.sql"`.
- **PostgreSQL (not run live):** load the CSV first, then replace `read_csv(...)`
  with the table name. Example:
  ```sql
  CREATE TABLE partd_geo_2023 (
      Prscrbr_Geo_Lvl TEXT, Prscrbr_Geo_Cd TEXT, Prscrbr_Geo_Desc TEXT,
      Brnd_Name TEXT, Gnrc_Name TEXT, Tot_Prscrbrs BIGINT, Tot_Clms BIGINT,
      Tot_30day_Fills DOUBLE PRECISION, Tot_Drug_Cst DOUBLE PRECISION,
      Tot_Benes DOUBLE PRECISION, GE65_Sprsn_Flag TEXT, GE65_Tot_Clms DOUBLE PRECISION,
      GE65_Tot_30day_Fills DOUBLE PRECISION, GE65_Tot_Drug_Cst DOUBLE PRECISION,
      GE65_Bene_Sprsn_Flag TEXT, GE65_Tot_Benes DOUBLE PRECISION,
      LIS_Bene_Cst_Shr DOUBLE PRECISION, NonLIS_Bene_Cst_Shr DOUBLE PRECISION,
      Opioid_Drug_Flag TEXT, Opioid_LA_Drug_Flag TEXT,
      Antbtc_Drug_Flag TEXT, Antpsyct_Drug_Flag TEXT
  );
  COPY partd_geo_2023 FROM 'data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv' WITH (FORMAT csv, HEADER true);
  ```
  The remaining SQL (GROUP BY, CASE, window-free aggregates) is plain standard SQL
  and runs unchanged in PostgreSQL.

**Hadoop / Oracle were NOT run live.** The JD names Hadoop/Oracle; this project
uses DuckDB (and the same SQL in PostgreSQL) as the stand-in, and says so plainly.

## Files

| File | Question |
|---|---|
| `01_kpi_totals.sql` | Headline totals, National rows only, 2023 |
| `02_top_drugs_by_cost.sql` | Top 20 drugs by total drug cost, with share |
| `03_brand_vs_generic_share.sql` | Brand vs generic cost / claims share (brand is a name proxy, see file header) |
| `04_state_share.sql` | State totals, share and cost per claim / fill / beneficiary-drug pair |
| `05_growth_2022_2023.sql` | 2022 -> 2023 growth by brand name, National rows only |

## Grain rule — read this first

- **National rows and State rows are two views of the same data. Never add them together.**
- Headline totals use National rows only (3,607 rows, 2023).
- State tables use State rows only (112,329 rows, 2023).
- State-level totals sum to $275,302,016,533.80, which is 99.82% of the National
  total ($275,803,243,232.31). The $501,226,698.51 gap is the published
  suppression / rounding difference between the two published views; it is
  reported, not hidden.
