<div align="center">

# 🧭 MarketScope AI

### See the business behind the name.

An AI-assisted company research and market intelligence app that turns web evidence and financial figures into a traceable, downloadable report.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![AI](https://img.shields.io/badge/AI-Gemini%20%2B%20Groq-2F8F78)

**[Live demo](https://marketscopeai-dvrycajqopcqwlharyf8xb.streamlit.app/)**

</div>

---

## Why I built it
Company research is usually scattered across websites, annual reports and spreadsheets, and it is hard to tell where a claim came from. MarketScope keeps the analysis, the numbers and the sources together.

## How it works

| Stage | What you do |
|---|---|
| **Brief** | Start a new dossier, open the fictional demo or reopen a saved one |
| **Gather** | Research company, competitors, industry, or SWOT and strategy |
| **Quantify** | Enter or import financial figures and see ratios and charts |
| **Verify** | Review, classify and check each source |
| **Publish** | Download the report as PDF, Word or Excel |

## Features
- **Evidence-based research:** Tavily searches the web and the AI is asked to cite what it finds.
- **AI fallback:** Gemini writes the analysis, with Groq as backup.
- **Financial analysis:** profitability, liquidity, leverage, efficiency and growth ratios, calculated in Python.
- **Honest gaps:** missing figures are shown as unavailable, not treated as zero.
- **Source register:** citation coverage, link checks and your own verification status.
- **Reports:** a designed PDF with charts and ratio tables, plus Word, Excel and CSV.
- **No server database:** save your dossier as a file and reopen it later.

## Tech stack
Python · Streamlit · Pandas · Plotly · Tavily · Google Gemini · Groq · ReportLab · python-docx · openpyxl · pytest

## Project structure
```
app.py            entry point
ms/
  screens.py      the five stages
  theme.py        design and animation
  dossier.py      demo data, save and reopen
  research.py     search, AI and sources
  finance.py      ratio calculations
  reports.py      PDF, Word and Excel exports
assets/           logo and icon
tests/            automated tests
```

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
The demo and financial analysis work without API keys.

## API keys
Add these to `.streamlit/secrets.toml` locally, or to **Secrets** on Streamlit Community Cloud. Never commit them.

```toml
TAVILY_API_KEY = "your-tavily-key"
GEMINI_API_KEY = "your-gemini-key"
GROQ_API_KEY = "your-groq-key"          # optional backup
GROQ_MODEL = "openai/gpt-oss-120b"      # needed with the Groq key
APP_PASSCODE = "choose-a-passcode"      # recommended for public apps
```

## Deploy
1. Push this repository to GitHub.
2. Create an app on [Streamlit Community Cloud](https://share.streamlit.io) with `app.py` as the main file.
3. Add your Secrets and reboot.

## Tests
```bash
python -m pytest
```

## Limitations
- AI summaries can be wrong, and a citation does not prove a claim.
- Financial figures are entered or imported by the user, not extracted from annual reports.
- No competitor financial benchmarking or positioning chart yet.
- Charts appear in the PDF only, not in Word or Excel.

## Roadmap
- Competitor benchmarking and positioning charts
- Reading financial statements from annual report PDFs
- Charts in Word and Excel exports

---

> ⚠️ **MarketScope AI can make mistakes. Please double-check responses against original sources.** It is not financial or investment advice.
