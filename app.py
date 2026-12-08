"""US Rx Sales, Growth and Share Analytics — Streamlit dashboard.

Reads only the small processed tables in data/processed/ (built by the notebook
from the downloaded CMS files). No raw CSV is loaded here, and no IQVIA,
Hadoop or Oracle data is used anywhere.

Run:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
PROC = ROOT / "data" / "processed"


def load(name):
    return pd.read_csv(PROC / name)


def money(x):
    return f"${x:,.0f}"


st.set_page_config(page_title="US Rx Sales, Growth and Share — CMS Part D 2023", layout="wide")
st.title("US Rx Sales, Growth and Share Analytics")
st.caption(
    "CMS Medicare Part D Prescribers by Geography and Drug, data year 2023. "
    "This is NOT IQVIA data. Tot_Drug_Cst is gross drug cost (no manufacturer rebates). "
    "Beneficiary counts summed across drugs count the same person once per drug."
)

totals = load("national_totals_2023.csv").iloc[0]
top_cost = load("top_drugs_by_cost_2023.csv")
top_claims = load("top_drugs_by_claims_2023.csv")
brand = load("brand_vs_generic_2023.csv")
states = load("state_summary_50_states_dc_2023.csv")
state_brand = load("state_brand_share_2023.csv")
growth_brand = load("growth_by_brand_name_2022_2023.csv")
growth_state = load("growth_by_state_2022_2023.csv")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total drug cost, 2023", money(totals["total_drug_cost_usd"]))
c2.metric("Total claims, 2023", f"{int(totals['total_claims']):,}")
c3.metric("Cost per claim", f"${totals['cost_per_claim_usd']:.2f}")
c4.metric("Cost per 30-day fill", f"${totals['cost_per_30day_fill_usd']:.2f}")

tab1, tab2, tab3, tab4 = st.tabs(["Top drugs", "Brand vs generic", "States", "Growth 2022-2023"])

with tab1:
    st.subheader("Top 20 drugs by total drug cost")
    show = top_cost[["Brnd_Name", "Gnrc_Name", "Tot_Clms", "Tot_Drug_Cst", "Tot_Benes", "share_of_total_cost"]].copy()
    show.columns = ["Brand name", "Generic name", "Claims", "Total drug cost ($)", "Beneficiaries (drug pairs)", "Share of total cost"]
    st.dataframe(show, use_container_width=True)
    st.bar_chart(top_cost.head(10).set_index("Brnd_Name")["Tot_Drug_Cst"])
    st.subheader("Top 20 drugs by claims — volume is generic-led")
    show2 = top_claims[["Brnd_Name", "Gnrc_Name", "Tot_Clms", "Tot_Drug_Cst", "Tot_Benes"]].copy()
    show2.columns = ["Brand name", "Generic name", "Claims", "Total drug cost ($)", "Beneficiaries (drug pairs)"]
    st.dataframe(show2, use_container_width=True)

with tab2:
    st.subheader("Brand vs generic — cost is brand-led, volume is generic-led")
    show = brand[["brand_label", "rows", "total_drug_cost_usd", "total_claims", "share_of_total_cost", "share_of_total_claims"]].copy()
    show.columns = ["Label", "Rows", "Total drug cost ($)", "Total claims", "Share of cost", "Share of claims"]
    st.dataframe(show, use_container_width=True)
    st.bar_chart(brand.set_index("brand_label")["total_drug_cost_usd"])
    st.subheader("Generic names with both brand and generic rows")
    both = load("generic_name_brand_vs_generic_2023.csv")
    showb = both.head(15)[["Gnrc_Name", "brand_cost_usd", "generic_cost_usd", "total_cost_usd", "brand_share_of_cost"]].copy()
    showb.columns = ["Generic name", "Brand cost ($)", "Generic cost ($)", "Total cost ($)", "Brand share of cost"]
    st.dataframe(showb, use_container_width=True)
    st.caption("Brand is a name proxy: Brnd_Name differs from Gnrc_Name. See README.md.")

with tab3:
    st.subheader("States — 50 states + DC")
    show = states[["Prscrbr_Geo_Desc", "total_drug_cost_usd", "total_claims", "cost_per_claim_usd",
                   "cost_per_30day_fill_usd", "cost_per_bene_usd", "share_of_national_cost"]].copy()
    show.columns = ["State", "Total drug cost ($)", "Claims", "Cost / claim ($)", "Cost / 30-day fill ($)",
                    "Cost / beneficiary-drug pair ($)", "Share of national cost"]
    st.dataframe(show, use_container_width=True)
    st.bar_chart(states.head(10).set_index("Prscrbr_Geo_Desc")["total_drug_cost_usd"])
    st.subheader("Brand share of cost by state")
    sb = state_brand.sort_values("brand_share_of_cost", ascending=False)
    showb = sb[["Prscrbr_Geo_Desc", "brand_cost_usd", "generic_cost_usd", "brand_share_of_cost"]].copy()
    showb.columns = ["State", "Brand cost ($)", "Generic cost ($)", "Brand share of cost"]
    st.dataframe(showb, use_container_width=True)

with tab4:
    st.subheader("Growth, 2022 to 2023 — by brand name")
    st.metric("Total cost growth", "14.74%", "+$35,437,360,063")
    st.metric("Total claims growth", "4.73%", "Cost per claim $155.69 to $170.57")
    growers = growth_brand[growth_brand["cost_2022"] > 0].sort_values("cost_change_usd", ascending=False).head(15)
    show = growers[["Brnd_Name", "cost_2022", "cost_2023", "cost_change_usd", "cost_growth_pct"]].copy()
    show.columns = ["Brand name", "Cost 2022 ($)", "Cost 2023 ($)", "Change ($)", "Growth"]
    st.dataframe(show, use_container_width=True)
    st.subheader("Largest falls")
    fallers = growth_brand[growth_brand["cost_2022"] > 0].sort_values("cost_change_usd").head(10)
    showf = fallers[["Brnd_Name", "cost_2022", "cost_2023", "cost_change_usd", "cost_growth_pct"]].copy()
    showf.columns = ["Brand name", "Cost 2022 ($)", "Cost 2023 ($)", "Change ($)", "Growth"]
    st.dataframe(showf, use_container_width=True)
    st.subheader("Growth by state")
    gs = growth_state[growth_state["is_50_states_dc"] == True].sort_values("cost_growth_pct", ascending=False)  # noqa: E712
    showg = gs[["Prscrbr_Geo_Desc", "cost_2022", "cost_2023", "cost_growth_pct"]].copy()
    showg.columns = ["State", "Cost 2022 ($)", "Cost 2023 ($)", "Growth"]
    st.dataframe(showg, use_container_width=True)
    st.caption(
        "Growth is joined by Brnd_Name, not Brnd_Name + Gnrc_Name: a few drugs change "
        "their generic-name spelling between years, and the wider join would show false moves."
    )

st.divider()
st.caption(
    "Source: CMS Medicare Part D Public Use File, Geography and Drug, data years 2022 and 2023. "
    "Not IQVIA data. Gross cost only — no rebates. Medicare Part D only."
)
