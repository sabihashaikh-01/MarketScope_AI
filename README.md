# MarketScope AI
AI-powered company research and market intelligence platform for financial analysis, competitor benchmarking, industry insights and evidence-backed reporting.

Company research is scattered and hard to trace. MarketScope keeps analysis, figures and sources in one dossier.

**Stages:** Brief → Gather → Quantify → Verify → Publish. A fictional demo works without API keys.

**Stack:** Streamlit, Pandas, Plotly, Tavily, Gemini with Groq fallback, ReportLab, python-docx, openpyxl.

**Layout:** `app.py` entry point; `ms/` screens, theme, dossier, finance, research and reports; `tests/`.

## Run
    pip install -r requirements.txt
    streamlit run app.py
Test with `python -m pytest`.

## Deploy
1. Upload this folder's contents to a GitHub repository.
2. On share.streamlit.io create an app from it, main file `app.py`.
3. Optional, for live research, paste into Secrets:

        TAVILY_API_KEY = "..."
        GEMINI_API_KEY = "..."
        APP_PASSCODE = "choose-one"

Groq fallback also needs `GROQ_API_KEY` and `GROQ_MODEL`; `GEMINI_MODEL` is optional. Set a passcode on public apps so visitors cannot spend your quota.

## Screenshots
To be added.

## Limitations and next steps
No competitor financial benchmarking or positioning chart, dedicated PDF extraction, or charts in Word and Excel. Live APIs have not been tested. History is the dossier file you download.
