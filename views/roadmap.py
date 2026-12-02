import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent


def render():
    st.title("Yol Haritası ve Sürümler")

    st.subheader("Prototip Sürüm Geçmişi")
    st.caption("Her sürüm, ilgili ayın proje ilerleme raporundaki iş paketi çıktılarıyla eşlenir.")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    st.markdown(changelog)

    st.subheader("Değerlendirme Veri Seti v1 — Örnek Kayıtlar (KT1)")
    ev = json.loads((ROOT / "data" / "eval_sample.json").read_text(encoding="utf-8"))
    st.caption(ev["note"])
    t1, t2 = st.tabs(["Soru-Cevap örnekleri", "NL2SQL örnekleri"])
    with t1:
        st.dataframe(pd.DataFrame(ev["qa_samples"]).rename(columns={
            "id": "ID", "question": "Soru", "reference": "Referans Yanıt", "source": "Kaynak",
        }), use_container_width=True, hide_index=True)
    with t2:
        for s in ev["nl2sql_samples"]:
            st.markdown(f"**{s['id']}** — {s['question']}")
            st.code(s["sql"], language="sql")

    st.subheader("Önümüzdeki Sürümler")
    st.markdown(
        "- **v0.5 (Aralık 2026):** Domain-adapte LLM v1 sonuçları, Qdrant üretim kurulumu, uçtan uca RAG pipeline ilk sürüm\n"
        "- **v0.6 (Ocak 2027):** KT2 paketi — LLM entegrasyonlu asistan, pipeline izleme ekranı\n"
        "- **v0.7–v0.8 (Şub–Mar 2027):** NL2SQL sorgu motoru ekranı (İP5), guardrail test paneli (İP6)\n"
        "- **v0.9 (Nis–May 2027):** Uyum/güvenlik test sonuçları (İP7), dashboard entegrasyonu (İP8)\n"
        "- **v1.0 (Haz–Tem 2027):** Pilot kullanım sürümü (İP9, KT5)"
    )
