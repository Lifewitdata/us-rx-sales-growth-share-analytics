# US Rx Sales, Growth and Share Analytics

https://us-rx-sales-growth-share-analytics-bb5omqqmskqrgqodnqupbs.streamlit.app/

**CMS Medicare Part D Prescribers by Geography and Drug, data years 2022 and 2023**

## Business problem

A US Supplier Services team needs reports, dashboards and presentations on
Sales, Rx and Patient data. The questions are the ones in the IQVIA US
Supplier Services JD: which drugs drive sales, how sales, growth and share
move by drug, brand vs generic and state, who the competitors are inside one
generic name, and where prescribing is expensive or concentrated.

## Data provenance — read this first

- **Source:** CMS (Centers for Medicare & Medicaid Services) Medicare Part D
  Prescribers by Geography and Drug, Public Use File. Data years **2023**
  (main) and **2022** (growth only).
- **Download links:**
  - 2023: https://data.cms.gov/sites/default/files/2025-04/9fe6b8a6-0cb9-4b7c-9760-87800da010a8/MUP_DPR_RY25_P04_V10_DY23_Geo.csv
  - 2022: https://data.cms.gov/sites/default/files/2024-05/410ed206-d782-4dba-b442-6bcd45ae2016/MUP_DPR_RY24_P04_V10_DY22_Geo.csv
- **Files downloaded and verified in this project:**
  - 2023: `MUP_DPR_RY25_P04_V10_DY23_Geo.csv`, 14,091,098 bytes, 115,936 rows,
    22 columns, SHA-256 `876ff262c8a3eb0b8fca312f2004f14d42a8bfd01829e0695d64e34b5191f4f8`
  - 2022: `MUP_DPR_RY24_P04_V10_DY22_Geo.csv`, 14,020,859 bytes, 115,396 rows,
    22 columns, SHA-256 `a26588a60a1e6db1d39b83d750ed68029b76d35bb08bd72a418172eca867f87`
- **This is NOT IQVIA data.** IQVIA NSP / NPA / Xponent are proprietary and
  licensed and were not used. Do not present any number here as IQVIA data.
- **Grain:** one row per drug per geography. National rows (3,607 in 2023)
  and State rows (112,329 in 2023) are two views of the same data.
  **Never add National and State rows together.** Headline totals use
  National rows only.
- **Columns used:** `Brnd_Name`, `Gnrc_Name`, `Tot_Prscrbrs`, `Tot_Clms`,
  `Tot_30day_Fills`, `Tot_Drug_Cst`, `Tot_Benes`, plus the age-65 splits and
  the opioid / antibiotic / antipsychotic flags. `Tot_Drug_Cst` is the
  aggregate drug cost paid for all claims, including ingredient cost,
  dispensing fee and sales tax. `Tot_Clms` includes original prescriptions
  and refills. Rows with fewer than 11 claims are excluded from the file.
- **Brand vs generic is a proxy, not a CMS flag:** a row is called Brand
  when `Brnd_Name` differs from `Gnrc_Name`, Generic when the two names are
  the same (e.g. Eliquis / Apixaban = Brand; Atorvastatin Calcium /
  Atorvastatin Calcium = Generic).
- **The Provider and Drug file (about 4.23 GB) was NOT downloaded or used.**
  There is therefore no prescriber-specialty analysis in this project.
  That is a stated gap, not a hidden one.

## Methods

1. Read both Geography files in pandas, one small step at a time
   (see the notebook).
2. Split National vs State, check missing values, duplicates and negatives,
   and reconcile State-row totals against National totals.
3. Build the brand proxy, cost-per-claim / cost-per-30-day-fill /
   cost-per-beneficiary ratios, and state tables (50 states + DC kept
   separate from territories).
4. Growth is 2022 to 2023, National rows only, joined by **Brnd_Name**.
   The join is by brand name on purpose: a few drugs change their
   generic-name spelling between years, so a Brnd_Name + Gnrc_Name join
   would split one drug in two and show false moves (Calquence is the
   worked example in the notebook).
5. The same totals were recomputed in DuckDB from the SQL files in `sql/`
   and in the pytest suite in `tests/`; all three agree.

## Headline results — 2023, National rows only unless stated

| Metric | Value |
|---|---:|
| Total drug cost | $275,803,243,232.31 |
| Total claims | 1,616,932,462 |
| Total 30-day fills | 2,949,249,174.1 |
| Beneficiary-drug pairs (same person counted once per drug — NOT unique patients) | 478,342,154 |
| Unique brand names | 3,458 |
| Unique generic names | 1,945 |
| Cost per claim | $170.57 |
| Cost per 30-day fill | $93.52 |
| Top 10 drugs, share of total cost | 25.79% |
| Top 5 states (50 states + DC), share of total cost | 37.11% |
| Brand share of cost / claims | 88.06% / 25.91% |
| Generic share of cost | 11.94% |
| Cost growth, 2022 to 2023 | 14.74% (+$35,437,360,063) |
| Claims growth, 2022 to 2023 | 4.73% |
| Cost per claim, 2022 to 2023 | $155.69 to $170.57 (+9.56%) |

### Top 5 drugs by total drug cost

| Rank | Brand name | Generic name | Total drug cost | Claims | Beneficiaries (drug pairs) | Share of cost |
|---:|---|---|---:|---:|---:|---:|
| 1 | Eliquis | Apixaban | $18,266,125,074 | 21,185,751 | 3,925,487 | 6.62% |
| 2 | Ozempic | Semaglutide | $9,190,971,978 | 6,925,667 | 1,463,887 | 3.33% |
| 3 | Jardiance | Empagliflozin | $8,836,719,625 | 8,149,965 | 1,881,944 | 3.20% |
| 4 | Trulicity | Dulaglutide | $7,360,917,528 | 5,313,751 | 938,286 | 2.67% |
| 5 | Xarelto | Rivaroxaban | $6,306,878,501 | 6,651,363 | 1,323,475 | 2.29% |

Top drug by claims is Atorvastatin Calcium: 68,467,282 claims,
$1,000,313,506 cost, 16,770,381 beneficiaries.
Top drug by beneficiaries is the same drug, with 16,770,381 beneficiaries.
Volume is generic-led; cost is brand-led.

### Top 5 states by total drug cost (50 states + DC, State rows only)

| Rank | State | Total drug cost | Share of national cost | Cost per 30-day fill |
|---:|---|---:|---:|---:|
| 1 | California | $27,103,681,723 | 9.83% | $97.80 |
| 2 | New York | $22,468,288,571 | 8.15% | $122.62 |
| 3 | Florida | $20,294,223,762 | 7.36% | $85.83 |
| 4 | Texas | $19,284,337,877 | 6.99% | $94.01 |
| 5 | Pennsylvania | $13,213,534,061 | 4.79% | $94.93 |

50 states + DC together are $272,346,535,279 (98.75% of national cost).
State rows in total sum to $275,302,016,534, 99.82% of the National
total; the $501,226,698.51 gap is the published suppression / rounding
difference between the two views.

State cost per 30-day fill (national: $93.52) — highest: District of Columbia
$154.16, New York $122.62, Alaska $117.23, Connecticut $113.83, Massachusetts
$109.73. Lowest: Wyoming $69.86, North Dakota $73.95, Montana $77.32,
Iowa $77.82, Rhode Island $79.62.
Brand share of cost by state (national: 88.06%) — highest: District of Columbia
90.19%, Louisiana 89.86%, Georgia 89.76%, Nevada 89.48%, West Virginia 89.31%.
Lowest: Minnesota 85.22%, Wyoming 85.64%, Rhode Island 86.04%, North Dakota
86.30%, Oregon 86.54%.

### Brand vs generic

Brand rows: 2,875 of 3,607 National rows, $242,860,093,923 of cost
(88.06%), 418,997,919 claims (25.91%),
$579.62 per claim. Generic rows: 732, $32,943,149,309 of cost
(11.94%), 1,197,934,543 claims, $27.50 per claim.
Brand cost grew 15.92% in 2022–2023; generic cost grew 6.72%.

### Competitor benchmarking — generic names with both brand and generic rows

454 generic names have both a brand row and a generic row.
Their combined cost is $57,305,438,007 (20.78% of national cost).

| Generic name | Total cost | Brand share of cost |
|---|---:|---:|
| Lenalidomide | $5,539,110,618 | 69.66% |
| Insulin Aspart | $2,479,847,954 | 99.32% |
| Insulin Lispro | $2,058,387,319 | 98.92% |
| Cyclosporine | $1,891,379,618 | 86.47% |
| Insulin Degludec | $1,809,288,430 | 99.99% |
| Tiotropium Bromide | $1,731,212,078 | 98.53% |
| Aripiprazole | $1,042,872,093 | 64.28% |
| Levothyroxine Sodium | $1,034,788,923 | 36.86% |

Lenalidomide is the live switch story: Revlimid (brand) fell $2,075,299,000
(-34.97%) while generic lenalidomide rose $1,232,216,000 (+274.90%).
Atorvastatin Calcium is the opposite end: brand share only 3.20% — the
generic has already won that market.

### Growth, 2022 to 2023 (by brand name)

Largest growers:

| Brand name | Cost 2022 | Cost 2023 | Change | Growth |
|---|---|---:|---:|---:|
| Ozempic | $4,627,113,505 | $9,190,971,978 | $4,563,858,472 | 98.63% |
| Eliquis | $15,216,720,040 | $18,266,125,074 | $3,049,405,034 | 20.04% |
| Jardiance | $5,850,089,428 | $8,836,719,625 | $2,986,630,197 | 51.05% |
| Mounjaro | $143,983,403 | $2,360,646,241 | $2,216,662,838 | 1539.53% |
| Farxiga | $2,583,896,970 | $4,340,456,951 | $1,756,559,981 | 67.98% |

Largest falls:

| Brand name | Cost 2022 | Cost 2023 | Change | Growth |
|---|---|---:|---:|---:|
| Revlimid | $5,933,955,368 | $3,858,656,312 | $-2,075,299,056 | -34.97% |
| Levemir Flextouch | $1,407,869,906 | $184,193,516 | $-1,223,676,390 | -86.92% |
| Latuda | $1,447,880,731 | $454,988,992 | $-992,891,739 | -68.58% |
| Cosentyx Pen (2 Pens) | $752,101,997 | $0 | $-752,101,997 | -100.00% |
| Imbruvica | $2,852,490,672 | $2,370,268,101 | $-482,222,571 | -16.91% |

Note on the Cosentyx row above: Cosentyx Pen (2 Pens) at -100% is a pack-name
change, not a market fall — Cosentyx Sensoready (2 Pens) appears in 2023 with
$852,362,590, and total Cosentyx cost across all pack names was $1,029,539,855 in 2022 and $1,188,176,090 in 2023. Do not quote the -100% as a real fall.

Semaglutide as a generic name grew $5,254,733,768 (+93.81%), from
$5,601,752,540 to $10,856,486,307. Tirzepatide (Mounjaro) grew 1,539.53%.
Arexvy is new in 2023 ($1,387,530,000) and has no growth rate, not 0%.
State growth (50 states + DC) — fastest: South Dakota +19.59%, Idaho +19.03%,
Arkansas +18.92%, Alaska +18.84%, Kansas +17.81%. Slowest: Oregon +9.89%,
North Dakota +10.39%, Hawaii +11.72%, New Hampshire +11.80%, Maryland +11.80%.

### Cost efficiency — most expensive per beneficiary (at least 1,000 beneficiaries)

| Brand name | Generic name | Beneficiaries | Total drug cost | Cost / beneficiary | Cost / 30-day fill |
|---|---|---:|---:|---:|---:|
| Trikafta | Elexacaftor/Tezacaftor/Ivacaft | 2,533 | $674,498,540 | $266,284 | $26,652 |
| Korlym | Mifepristone | 1,057 | $228,667,041 | $216,336 | $32,897 |
| Uptravi | Selexipag | 3,725 | $757,886,321 | $203,459 | $22,511 |
| Orenitram Er | Treprostinil Diolamine | 1,010 | $182,502,518 | $180,696 | $11,252 |
| Vyndamax | Tafamidis | 7,586 | $1,349,397,940 | $177,880 | $22,056 |

Cheapest per 30-day fill at high volume (at least 1,000,000 claims):
Hydrochlorothiazide $2.15, Vitamin D2 $3.00, Furosemide $3.33,
Amlodipine Besylate $3.59.

### Flag groups (National rows, 2023)

- Opioid drugs: 47 rows, $2,408,933,713 cost, 59,654,486 claims
- Antibiotic drugs: 163 rows, $2,924,920,879 cost, 70,927,979 claims
- Antipsychotic drugs: 67 rows, $8,320,065,141 cost, 28,742,002 claims
- Age 65+ cost where reported: $211,105,009,817 (76.54% of national cost),
  with 366 National rows missing a GE65 value — that share is reported
  with that caveat.

## What the numbers say

- Eliquis is the single biggest cost line: $18.27bn, 6.62% of all Part D cost.
- Growth is price-and-mix, not volume: cost grew 14.74% while claims grew 4.73%.
- GLP-1 / SGLT2 drugs are the growth story: Ozempic +98.63%, Jardiance +51.05%,
  Farxiga +67.98%, Mounjaro from $0.14bn to $2.36bn.
- Concentration is the risk: top 10 drugs hold 25.79% of cost, top 5 states 37.11%.
- States differ by almost 2x on cost per fill: DC $154.16 vs Wyoming $69.86.
  Benchmark every state against the $93.52 national figure first.

## How to run

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/jupyter nbconvert --to notebook --execute US_Rx_Sales_Growth_Share_Analytics.ipynb --output US_Rx_Sales_Growth_Share_Analytics.ipynb --ExecutePreprocessor.timeout=120
.venv/bin/python -m pytest tests/ -q
.venv/bin/streamlit run app.py
```

The notebook re-reads the raw CSVs in `data/raw/` and rebuilds the tables in
`data/processed/`. The raw files are git-ignored; download them from the links
above if they are missing. The GitHub Actions test workflow downloads both
source files and verifies their SHA-256 checksums before running pytest. The
Excel pack is `US_Rx_Sales_Growth_Share_KPI_Pack_2023.xlsx` (build it again
with the notebook numbers if you change the analysis).

## Project structure

```
US_Rx_Sales_Growth_Share_Analytics.ipynb   main analysis, 232 cells
app.py                                       Streamlit dashboard
US_Rx_Sales_Growth_Share_KPI_Pack_2023.xlsx  Excel KPI pack
sql/                                         5 SQL files + README (DuckDB verified)
tests/test_headlines.py                      10 pytest tests
data/raw/                                    downloaded CMS CSVs (git-ignored)
data/processed/                              aggregated tables built by the notebook
requirements.txt
```

## Honest limits

- Tot_Drug_Cst is **gross** cost. It does not subtract manufacturer rebates,
  so it overstates net spending for many brand drugs.
- Medicare Part D only. No commercial insurance, Medicaid, cash, or Part B
  office-administered drugs.
- Tot_Benes summed across drugs counts the same person once per drug.
  It is not a unique-patient count, and 196 National rows have Tot_Benes
  suppressed (missing).
- Rows with fewer than 11 claims are excluded from the published file.
- 2023 is the latest year used here, with about a 2-year publication lag.
- Brand is a name proxy, not a CMS flag.
- One State-level row has no geography name (Trazodone Hcl, 11 claims,
  $77.45). It is kept in the raw file, excluded from the state tables, and
  is negligible ($77.45 against $275.8bn).
- SQL was run in DuckDB. Hadoop / Oracle were **not** run live.
- The Provider and Drug file was **not** used, so there is no
  prescriber-specialty analysis. The LIS share columns were not used
  (their units are not a 0–100 share in the file as published).
- Growth by brand name can still be distorted by pack-name changes
  (Cosentyx Pen (2 Pens) disappears and Cosentyx Sensoready (2 Pens)
  appears in 2023). The notebook flags these cases; do not quote a
  -100% fall for a renamed pack as a real market fall.
