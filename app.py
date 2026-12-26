from pathlib import Path

import streamlit as st
from ms import screens, theme

ASSETS = Path(__file__).parent / "assets"
LOGO, ICON = ASSETS / "logo.svg", ASSETS / "favicon.svg"
icon = str(ICON) if ICON.is_file() else None

st.set_page_config(page_title="MarketScope AI", page_icon=icon or "🧭", layout="wide")
st.markdown(theme.CSS, unsafe_allow_html=True)
if LOGO.is_file():
    st.logo(str(LOGO), size="large", icon_image=icon)
st.navigation([st.Page(screens.brief, title="Brief", default=True)] +
    [st.Page(f, title=f.__name__.title(), url_path=f.__name__) for f in (screens.gather, screens.quantify, screens.verify, screens.publish)],
    position="top").run()
st.markdown('<footer style="margin-top:4rem;border-top:1px solid #D2A960;padding-top:1rem;text-align:center;font-size:.85rem;color:#A9B6C2">MarketScope AI can make mistakes. Please double-check responses against original sources.</footer>', unsafe_allow_html=True)
