from pathlib import Path

import streamlit as st

VERSION = (Path(__file__).resolve().parent / "VERSION").read_text(encoding="utf-8").strip()

st.set_page_config(
    page_title="Treasury Copilot — GLNG-005",
    page_icon="🏦",
    layout="wide",
)
st.session_state["app_version"] = f"v{VERSION}"

from views import benchmark, chat, knowledge, overview, roadmap  # noqa: E402

PAGES = {
    "Genel Bakış": overview.render,
    "Hazine Asistanı": chat.render,
    "Bilgi Tabanı & RAG": knowledge.render,
    "Model Benchmark (İP3)": benchmark.render,
    "Yol Haritası & Sürümler": roadmap.render,
}

with st.sidebar:
    st.markdown(
        "<h2 style='color:#1F3864; margin-bottom:0'>GELENGİ TECH</h2>"
        "<p style='color:#2E5FA3; margin-top:0'><b>Treasury Copilot</b><br>"
        "<span style='color:#666666; font-size:0.85em'>GenAI Destekli Akıllı Hazine Karar Asistanı</span></p>",
        unsafe_allow_html=True,
    )
    page = st.radio("Ekranlar", list(PAGES.keys()), label_visibility="collapsed")
    st.divider()
    st.caption(
        f"Proje: **GLNG-005** · Konya Teknokent  \n"
        f"Prototip sürümü: **v{VERSION}** (Kasım 2026)  \n"
        f"Deneysel Geliştirme · Ağu 2026 – Tem 2027"
    )
    st.caption("⚠️ Demo ortamı: tüm veriler sentetik/temsilidir; gerçek kurum verisi içermez.")

PAGES[page]()
