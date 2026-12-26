import streamlit as st
from ms import screens, theme

st.set_page_config(page_title="MarketScope AI", page_icon="assets/favicon.svg", layout="wide")
st.markdown(theme.CSS, unsafe_allow_html=True)
st.logo("assets/logo.svg", size="large", icon_image="assets/favicon.svg")
st.navigation([st.Page(screens.brief, title="Brief", default=True)] +
    [st.Page(f, title=f.__name__.title(), url_path=f.__name__) for f in (screens.gather, screens.quantify, screens.verify, screens.publish)],
    position="top").run()
st.markdown('<footer style="margin-top:4rem;border-top:1px solid #D2A960;padding-top:1rem;text-align:center;font-size:.85rem;color:#A9B6C2">MarketScope AI can make mistakes. Please double-check responses against original sources.</footer>', unsafe_allow_html=True)
