import json
import streamlit as st
from ms.research import SECTIONS, valid_url

def new(company="", website="", period="Latest"):
    return {"company":company,"website":website,"period":period,"sections":{},"sources":[],"providers":[],"financials":[],"fin_label":""}

def current():
    return st.session_state.setdefault("r", new())

def demo():
    r = new("Aster & Vale Instruments (fictional)", period="FY2023 to FY2025")
    cols = ["revenue","cost_of_revenue","gross_profit","operating_income","net_income","total_assets","total_liabilities","shareholders_equity","current_assets","current_liabilities","inventory","total_debt"]
    data = {2023:[840,520,320,101,68,760,400,360,310,210,88,190], 2024:[1000,600,400,150,105,900,450,450,380,220,110,200], 2025:[1180,690,490,205,148,1010,470,540,450,240,125,190]}
    r["financials"] = [{"year":y, **dict(zip(cols,v))} for y,v in data.items()]
    r["fin_label"] = "Fictional demonstration data"
    r["sections"] = {
      "Company Intelligence":"**Sample text about a fictional company.** Makes precision sensors for industrial customers. [S1]\n\nRevenue comes from hardware sales and calibration contracts. [S1]",
      "SWOT & Strategy":"**Sample text.**\n\n- Strength: margins widened over three years.\n- Weakness: inventory is rising.\n- Opportunity: recurring service contracts. [S2]\n- Threat: lower-cost entrants. [S2]"}
    r["sources"] = [{"id":f"S{i}","title":f"Fictional sample source {i}","url":f"https://example.com/{i}","publisher":"example.com","published":"Unknown","retrieved":"Sample","category":"Demo","claim":"","type":"Unverified","verification":"Not reviewed","link":"Not checked","excerpt":""} for i in (1,2)]
    return r

def restore(raw):
    """Validate an uploaded dossier file; raise ValueError if it is not one."""
    try:
        d, base = json.loads(raw), new()
        r = {k: d[k] for k in base}
        assert all(type(r[k]) is type(v) for k,v in base.items())
        assert all(k in SECTIONS and isinstance(v,str) for k,v in r["sections"].items())
        keys = set(demo()["sources"][0])
        assert all(set(s) == keys and all(isinstance(v,str) for v in s.values()) and valid_url(s["url"]) for s in r["sources"])
        assert all(isinstance(x,dict) and isinstance(x.get("year"),int) and all(v is None or isinstance(v,(int,float)) for v in x.values()) for x in r["financials"])
        assert all(isinstance(p,str) for p in r["providers"])
    except (AssertionError, KeyError, TypeError, json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError("This is not a valid MarketScope dossier file.")
    r["sections"] = {k: v.replace("![","[") for k,v in r["sections"].items()}
    return r
