import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
from ms import dossier, reports, theme
from ms.finance import FIELDS, RATIOS, analyse, clean
from ms.research import SECTIONS, coverage, link_status, research, secret, generate

def brief():
    st.markdown('<div class="hero"><div><h1>Chart the company <i>before</i> you judge it.</h1><p>MarketScope AI turns figures and web evidence into a research dossier you can trace, challenge and export.</p></div>'+theme.ROSE+'</div>'
      '<div class="route"><div><b>Gather</b>Collect sources and analysis</div><div><b>Quantify</b>Calculate the ratios</div><div><b>Verify</b>Review every source</div><div><b>Publish</b>Export the dossier</div></div>', unsafe_allow_html=True)
    a, b = st.columns(2)
    if a.button("Explore the demo dossier", type="primary"):
        st.session_state.r = dossier.demo()
    if b.button("Start a blank dossier"):
        st.session_state.r = dossier.new()
    f = st.file_uploader("Or reopen a saved dossier (.json)", type="json")
    if f and st.button("Open dossier"):
        try: st.session_state.r = dossier.restore(f.getvalue())
        except ValueError as e: st.error(str(e))
    if dossier.current()["company"]:
        st.success(f"Open now: {dossier.current()['company']}. Use the stages at the top.")

def gather():
    st.title("Gather"); r = dossier.current()
    company = st.text_input("Company name or ticker", r["company"], max_chars=80).strip()
    website = st.text_input("Website (optional)", r["website"], max_chars=200).strip()
    period = st.text_input("Reporting period", r["period"], max_chars=30).strip()
    name = st.radio("Research lens", list(SECTIONS), horizontal=True)
    ready = bool(secret("TAVILY_API_KEY") and (secret("GEMINI_API_KEY") or (secret("GROQ_API_KEY") and secret("GROQ_MODEL"))))
    code = secret("APP_PASSCODE")
    if not ready:
        st.info("Live research is off. Add a Tavily key and a Gemini key (or a Groq key and model) in the app secrets.")
    elif code:
        ready = st.text_input("Passcode for live research", type="password") == code
    if ready and st.button("Test AI connection"):
        try: st.success(f"{generate('Reply with OK')[1]} is working.")
        except RuntimeError as e: st.error(str(e))
    if st.button("Run research", type="primary", disabled=not (ready and company)):
        if company != r["company"]: r = st.session_state.r = dossier.new(company)
        r.update(website=website, period=period)
        try:
            with st.spinner("Collecting evidence and analysing it"): research(r, name)
        except requests.RequestException: st.error("Search failed or is rate-limited. Try again shortly.")
        except RuntimeError as e: st.error(str(e))
    if name in r["sections"]:
        st.caption(f"AI interpretation or sample text on {r['company']}. Check it in Verify.")
        st.markdown(r["sections"][name])

def look(fig):
    fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#14332E", legend_title_text="")
    st.plotly_chart(fig, theme=None)

def quantify():
    st.title("Quantify"); r = dossier.current()
    with st.expander("Add or edit figures", expanded=not r["financials"]):
        st.caption("Use one currency and unit. Leave unknown values blank.")
        f = st.file_uploader("Import CSV or Excel", type=["csv","xlsx"])
        try:
            start = pd.DataFrame(r["financials"], columns=["year"]+FIELDS)
            if f: start = clean(pd.read_csv(f) if f.name.lower().endswith(".csv") else pd.read_excel(f))
            edited = st.data_editor(start.astype(float), num_rows="dynamic", hide_index=True)
            if st.button("Save figures"):
                saved = clean(edited)
                r["financials"] = json.loads(saved.to_json(orient="records"))
                r["fin_label"] = "User provided, not independently verified"
                st.rerun()
        except Exception as e:
            st.error(f"Could not read the figures. {e}")
        st.download_button("CSV template", ",".join(["year"]+FIELDS), "template.csv")
    if not r["financials"]: return
    st.caption(r["fin_label"])
    d = clean(pd.DataFrame(r["financials"])); res = analyse(d); last = res.iloc[-1]; x = d.iloc[-1]
    for col, n in zip(st.columns(4), ["Net margin","Return on equity","Current ratio","Debt to equity"]):
        col.metric(n, "n/a" if pd.isna(last[n]) else (f"{last[n]:.1%}" if RATIOS[n][2] else f"{last[n]:.2f}×"))
    parts = x[["revenue","cost_of_revenue","operating_income","net_income"]]
    if parts.notna().all():
        rev, cost, op, net = parts
        st.subheader(f"Where revenue went in {int(x.year)}")
        look(go.Figure(go.Waterfall(x=["Revenue","Direct costs","Operating costs","Interest, tax, other","Net income"],
            y=[rev,-cost,-(rev-cost-op),net-op,net], measure=["absolute"]+["relative"]*3+["total"],
            increasing={"marker":{"color":"#2F8F78"}}, decreasing={"marker":{"color":"#C4431F"}}, totals={"marker":{"color":"#D99A14"}})))
    st.subheader("Margin course")
    fig = px.line(res, x="year", y=["Gross margin","Operating margin","Net margin"], markers=True, color_discrete_sequence=["#14332E","#2F8F78","#C4431F"])
    fig.update_layout(xaxis_dtick=1, yaxis_tickformat=".0%"); look(fig)
    st.subheader("Every ratio")
    pct = {n for n,v in RATIOS.items() if v[2]} | {"Revenue growth","Net income growth"}
    st.dataframe(pd.DataFrame({str(int(row.year)): {n: "—" if pd.isna(row[n]) else f"{row[n]:.1%}" if n in pct else f"{row[n]:.2f}×" for n in res.columns[1:]} for _,row in res.iterrows()}))
    with st.expander("Formulas and assumptions"):
        for n,v in RATIOS.items(): st.markdown(f"**{n}:** {v[3]}. {v[4]}.")
        st.write("Year-end balances. Growth needs consecutive years and a positive base. Negative equity hides equity ratios.")

def verify():
    st.title("Verify"); r = dossier.current()
    if not r["sources"]:
        st.info("No sources yet. Run research in Gather."); return
    share, unknown = coverage(r)
    a,b,c = st.columns(3)
    a.metric("Sources", len(r["sources"])); b.metric("Long lines citing one", f"{share:.0%}")
    c.metric("Verified by you", sum(s["verification"]=="Verified by me" for s in r["sources"]))
    if unknown: st.error("Cited but not in the register: " + ", ".join(unknown))
    edited = st.data_editor(pd.DataFrame(r["sources"]).drop(columns="excerpt"), hide_index=True,
        disabled=["id","title","url","publisher","published","retrieved","category","link"],
        column_config={"url": st.column_config.LinkColumn(),
          "type": st.column_config.SelectboxColumn(options=["Official / Primary","Reputable Secondary","User Provided","AI Interpretation","Unverified"]),
          "verification": st.column_config.SelectboxColumn(options=["Not reviewed","Verified by me","Disputed"])})
    if st.button("Save review"):
        for s,row in zip(r["sources"], edited.to_dict("records")): s.update({k: row[k] or "" for k in ("claim","type","verification")})
        st.rerun()
    if st.button("Check links"):
        for s in r["sources"]: s["link"] = link_status(s["url"])
        st.rerun()
    st.caption(reports.LIMITS)

def publish():
    st.title("Publish"); r = dossier.current()
    if not (r["company"] and (r["sections"] or r["financials"])):
        st.info("Open the demo, run research or add figures first."); return
    st.subheader(r["company"])
    for col,(label,ext,make) in zip(st.columns(3), (("PDF","pdf",reports.pdf),("Word","docx",reports.docx),("Excel","xlsx",reports.xlsx))):
        col.download_button(f"Download {label}", make(r), f"MarketScope_report.{ext}")
    st.download_button("Source register (CSV)", reports.register(r).to_csv(index=False), "sources.csv")
    st.download_button("Save dossier to reopen later", json.dumps(r), "dossier.json")
    st.caption("Nothing is stored on the server. Keep the dossier file as your research history.")
