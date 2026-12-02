import pandas as pd
import streamlit as st

from core.retrieval import get_retriever

PIPELINE = [
    ("Ingest", "Doküman toplama, temizleme, normalizasyon, sürümleme", "✅ v1 tamam"),
    ("Chunk + Embed", "Türkçe finansal metin için seçilmiş chunk boyutu ve çok dilli embedding", "✅ Strateji kesinleşti"),
    ("Index (Qdrant)", "Hibrit arama: anahtar kelime + semantik, metadata filtreleme", "🔵 Kurulum: Aralık"),
    ("Retrieve + Rerank", "Top-k geri getirme ve yeniden sıralama", "🔵 İP4"),
    ("Generate", "Domain-adapte LLM ile kaynak gösteren yanıt üretimi", "⚪ KT2 — Ocak 2027"),
]


def render():
    st.title("Bilgi Tabanı ve RAG")
    r = get_retriever()
    m = r.meta

    c1, c2, c3 = st.columns(3)
    c1.metric("Bilgi Tabanı", "v1", f"{m['chunk_count']} parça (demo alt küme)")
    c2.metric("Vektör DB (üretim)", "Qdrant", "pgvector yedek")
    c3.metric("Son indeksleme", m["indexed_at"], "RAG Tasarım Dok. v1.0")

    st.subheader("RAG Pipeline (İP2 tasarımı → İP4 kurulumu)")
    cols = st.columns(len(PIPELINE))
    for col, (step, desc, status) in zip(cols, PIPELINE):
        col.markdown(
            f"<div style='border:1px solid rgba(11,11,11,0.10); border-radius:8px; padding:10px; height:170px; background:#ffffff'>"
            f"<b style='color:#1F3864'>{step}</b><br>"
            f"<span style='color:#666666; font-size:0.8em'>{desc}</span><br><br>"
            f"<span style='font-size:0.8em'>{status}</span></div>",
            unsafe_allow_html=True,
        )
    st.caption(f"ℹ️ {m['embedding_note']}")

    st.subheader("Geri Getirme (Retrieval) Denemesi")
    q = st.text_input("Sorgu", placeholder="Örn: teminat çağrısı valör", key="kb_query")
    if q:
        hits = r.search(q, top_k=4)
        for h in hits:
            score = max(0.0, min(1.0, h["score"]))
            st.markdown(f"**{h['source']}** · *{h['category']}* · `{h['id']}`")
            st.progress(score, text=f"Benzerlik: {h['score']:.2f}")
            st.caption(h["text"][:300] + ("…" if len(h["text"]) > 300 else ""))
            st.divider()

    st.subheader("Doküman Envanteri")
    df = pd.DataFrame([
        {"ID": c["id"], "Kaynak": c["source"], "Kategori": c["category"], "Dönem": c["date"],
         "Uzunluk (karakter)": len(c["text"])}
        for c in r.chunks
    ])
    cat = st.multiselect("Kategori filtresi", sorted(df["Kategori"].unique()), default=None)
    if cat:
        df = df[df["Kategori"].isin(cat)]
    st.dataframe(df, use_container_width=True, hide_index=True)
