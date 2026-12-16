"""Run the BEACON website on Streamlit Community Cloud.

Streamlit cannot run a Flask server, so this entry point exports the site as static pages
(build_static.py) and serves them through Streamlit's component file server, full screen.
Navigation, maps, the EaR Lab and the letter builder work inside the page as usual. The
export is redone every five minutes, which refreshes the live DNO power-cut data.

    streamlit run streamlit_app.py
"""
from __future__ import annotations

import re
import shutil
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from build_static import build

ROOT = Path(__file__).resolve().parent
SITE = ROOT / ".site"
READY = ('<script>try{window.parent.postMessage({isStreamlitMessage:true,type:"streamlit:componentReady",'
         'apiVersion:1},"*")}catch(e){}</script>')
# Streamlit draws component frames with scrolling="no", so the page body scrolls instead. The outer
# document is clipped so that focusing a hidden radio button cannot scroll the whole page out of view.
SCROLL = ("<style>html{height:100%;overflow:hidden;overflow:clip}body{height:100%;overflow-y:auto}"
          ".segmented{position:relative}</style>")
EXTERNAL = re.compile(r'href="(https?://[^"]+)"(?![^>]*target=)')

st.set_page_config(page_title="BEACON: keeping 999 alive in power cuts", page_icon="📡", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown("""<style>
header[data-testid="stHeader"], footer, #MainMenu, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], [data-testid="stSidebar"] { display: none !important; }
.block-container, [data-testid="stMainBlockContainer"] { padding: 0 !important; max-width: 100% !important; }
[data-testid="stAppViewContainer"], [data-testid="stMain"] { padding: 0 !important; overflow: hidden; }
iframe { display: block; width: 100% !important; height: 100vh !important; border: 0; }
</style>""", unsafe_allow_html=True)


@st.cache_data(ttl=300, show_spinner="Loading the latest power-cut data...")
def build_site(scroll: str) -> float:
    """Export every page, open outside links in a new tab, and swap the new export in.

    The injected style is an argument so that changing it invalidates Streamlit's cache."""
    fresh = ROOT / ".site-new"
    for page in build(fresh):
        html = EXTERNAL.sub(r'href="\1" target="_blank" rel="noopener"', page.read_text(encoding="utf-8"))
        html = html.replace("</head>", scroll + "</head>")
        page.write_text(html.replace("</body>", READY + "</body>"), encoding="utf-8")
    if SITE.exists():
        shutil.rmtree(SITE)
    fresh.rename(SITE)
    return time.time()


built_at = build_site(SCROLL)
beacon_site = components.declare_component("beacon_site", path=str(SITE))
beacon_site(built_at=built_at, key="beacon", default=None)
