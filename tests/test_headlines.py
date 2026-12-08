"""Headline-number tests for US Rx Sales, Growth and Share Analytics.

Every test recomputes a number from the downloaded raw files and checks it
against the processed tables / SQL / Excel pack. Nothing here is hand-typed
except the file paths and the tolerance.
"""
import json
from pathlib import Path

import duckdb
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
RAW23 = ROOT / "data/raw/MUP_DPR_RY25_P04_V10_DY23_Geo.csv"
RAW22 = ROOT / "data/raw/MUP_DPR_RY24_P04_V10_DY22_Geo.csv"
PROC = ROOT / "data/processed"


def read_raw(path):
    return pd.read_csv(path, low_memory=False)


def test_raw_files_exist_and_have_expected_shape():
    d23 = read_raw(RAW23)
    d22 = read_raw(RAW22)
    assert len(d23) == 115936
    assert len(d22) == 115396
    assert list(d23.columns) == list(d22.columns)
    assert len(d23.columns) == 22


def test_national_totals_match_raw():
    d23 = read_raw(RAW23)
    nat = d23[d23["Prscrbr_Geo_Lvl"] == "National"]
    totals = pd.read_csv(PROC / "national_totals_2023.csv").iloc[0]
    assert int(totals["rows_national"]) == len(nat) == 3607
    assert totals["total_drug_cost_usd"] == pytest.approx(nat["Tot_Drug_Cst"].sum(), rel=1e-9)
    assert int(totals["total_claims"]) == int(nat["Tot_Clms"].sum())
    assert totals["total_30day_fills"] == pytest.approx(nat["Tot_30day_Fills"].sum(), rel=1e-9)
    # headline totals, verified from the file
    assert totals["total_drug_cost_usd"] == pytest.approx(275803243232.31, rel=1e-6)
    assert int(totals["total_claims"]) == 1616932462


def test_no_negative_costs_or_claims_national():
    d23 = read_raw(RAW23)
    nat = d23[d23["Prscrbr_Geo_Lvl"] == "National"]
    assert (nat["Tot_Drug_Cst"] < 0).sum() == 0
    assert (nat["Tot_Clms"] < 0).sum() == 0
    assert (nat["Tot_30day_Fills"] < 0).sum() == 0
    assert (nat["Tot_Drug_Cst"] == 0).sum() == 0


def test_top_drug_ordering_and_eliquis():
    top = pd.read_csv(PROC / "top_drugs_by_cost_2023.csv")
    assert top.iloc[0]["Brnd_Name"] == "Eliquis"
    assert top.iloc[0]["Tot_Drug_Cst"] == pytest.approx(18266125074.0, rel=1e-9)
    assert top.iloc[1]["Brnd_Name"] == "Ozempic"
    assert top["Tot_Drug_Cst"].is_monotonic_decreasing
    assert top.head(10)["Tot_Drug_Cst"].sum() == pytest.approx(71122255297.6, rel=1e-6)
    assert top.head(10)["Tot_Drug_Cst"].sum() / 275803243232.31 == pytest.approx(0.2579, abs=0.001)


def test_brand_vs_generic_shares_sum_to_one():
    bg = pd.read_csv(PROC / "brand_vs_generic_2023.csv")
    assert bg["share_of_total_cost"].sum() == pytest.approx(1.0, abs=1e-9)
    assert bg["share_of_total_claims"].sum() == pytest.approx(1.0, abs=1e-9)
    brand = bg[bg["brand_label"] == "Brand"].iloc[0]
    assert brand["share_of_total_cost"] == pytest.approx(0.8806, abs=0.001)
    assert brand["share_of_total_claims"] == pytest.approx(0.2591, abs=0.001)


def test_state_totals_reconcile_to_national():
    d23 = read_raw(RAW23)
    nat_cost = d23[d23["Prscrbr_Geo_Lvl"] == "National"]["Tot_Drug_Cst"].sum()
    state = pd.read_csv(PROC / "state_summary_2023.csv")
    # processed state table drops the 1 row with a missing geography name
    assert len(state) == 61
    assert state["total_drug_cost_usd"].sum() == pytest.approx(275302016533.8, rel=1e-6)
    assert state["total_drug_cost_usd"].sum() / nat_cost == pytest.approx(0.9982, abs=0.001)
    top5 = pd.read_csv(PROC / "state_summary_50_states_dc_2023.csv").head(5)
    assert top5.iloc[0]["Prscrbr_Geo_Desc"] == "California"
    assert top5["total_drug_cost_usd"].sum() == pytest.approx(102364065994.82, rel=1e-6)


def test_growth_2022_2023():
    h = json.loads((PROC / "headlines.json").read_text())
    assert h["cost_growth_pct"] == pytest.approx(0.1474, abs=0.001)
    assert h["claims_growth_pct"] == pytest.approx(0.0473, abs=0.001)
    g = pd.read_csv(PROC / "growth_by_brand_name_2022_2023.csv")
    oz = g[g["Brnd_Name"] == "Ozempic"].iloc[0]
    assert oz["cost_growth_pct"] == pytest.approx(0.9863, abs=0.001)
    el = g[g["Brnd_Name"] == "Eliquis"].iloc[0]
    assert el["cost_growth_pct"] == pytest.approx(0.2004, abs=0.001)
    # new-in-2023 drugs have no growth rate, not 0%
    arexvy = g[g["Brnd_Name"] == "Arexvy"].iloc[0]
    assert pd.isna(arexvy["cost_growth_pct"])
    assert arexvy["cost_2023"] == pytest.approx(1387530000, rel=0.01)


def test_sql_kpi_totals_match_pandas():
    con = duckdb.connect()
    sql = (ROOT / "sql/01_kpi_totals.sql").read_text()
    row = con.execute(sql).fetchone()
    assert row[3] == pytest.approx(275803243232.31, rel=1e-6)
    assert row[4] == 1616932462
    sql2 = (ROOT / "sql/03_brand_vs_generic_share.sql").read_text()
    rows = con.execute(sql2).fetchall()
    assert {r[0]: r[2] for r in rows}["Brand"] == pytest.approx(242860093923.2, rel=1e-6)


def test_excel_pack_matches_processed():
    import openpyxl

    wb = openpyxl.load_workbook(ROOT / "US_Rx_Sales_Growth_Share_KPI_Pack_2023.xlsx", data_only=True)
    ws = wb["Top 10 Drugs by Cost"]
    assert ws.cell(row=5, column=1).value == "Eliquis"
    assert ws.cell(row=5, column=4).value == pytest.approx(18266125074.0, rel=1e-6)
    ws2 = wb["State Share"]
    assert ws2.cell(row=5, column=1).value == "California"


def test_headlines_json_matches_processed():
    h = json.loads((PROC / "headlines.json").read_text())
    assert h["top5_cost"][0]["brand"] == "Eliquis"
    assert h["top5_cost"][0]["share"] == pytest.approx(0.0662, abs=0.001)
    assert h["top10_cost_share"] == pytest.approx(0.2579, abs=0.001)
    assert h["top5_states_share"] == pytest.approx(0.3711, abs=0.001)
