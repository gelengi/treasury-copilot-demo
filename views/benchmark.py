import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import palette as P

DATA = Path(__file__).resolve().parent.parent / "data"


def _load():
    return json.loads((DATA / "benchmark_results.json").read_text(encoding="utf-8"))


def render():
    st.title("Model Benchmark — İP3")
    bm = _load()
    st.caption(f"Değerlendirme seti: {bm['meta']['eval_set']} · Ölçüm protokolü v1.0 · Dönem: {bm['meta']['period']}")
    st.warning(bm["meta"]["note"], icon="⚠️")

    targets = bm["meta"]["targets"]
    base = pd.DataFrame(bm["baseline"])
    lora = pd.DataFrame(bm["lora_checkpoints"])

    st.subheader("Baseline Kıyaslama (RAG'li kurgu)")
    show = base.rename(columns={
        "model": "Model", "params": "Parametre", "qa_accuracy": "QA Doğruluk (%)",
        "nl2sql_accuracy": "NL2SQL Doğruluk (%)", "hallucination": "Halüsinasyon (%)",
        "latency_s": "Yanıt Süresi (sn)", "citation_rate": "Kaynak Gösterme (%)",
        "shortlist": "Kısa Liste",
    })
    show["Kısa Liste"] = show["Kısa Liste"].map({True: "✓", False: ""})
    st.dataframe(show, use_container_width=True, hide_index=True)

    st.subheader("LoRA Domain Adaptasyonu — Ara Kontrol Noktası")
    merged_rows = []
    for _, lr in lora.iterrows():
        b = base[base["model"] == lr["model"]].iloc[0]
        merged_rows.append((lr["model"], "QA Doğruluk", b["qa_accuracy"], lr["qa_accuracy"], targets["qa_accuracy"]))
        merged_rows.append((lr["model"], "NL2SQL Doğruluk", b["nl2sql_accuracy"], lr["nl2sql_accuracy"], targets["nl2sql_accuracy"]))

    metrics = ["QA Doğruluk", "NL2SQL Doğruluk"]
    tabs = st.tabs(metrics)
    for tab, metric in zip(tabs, metrics):
        rows = [r for r in merged_rows if r[1] == metric]
        models = [r[0] for r in rows]
        fig = go.Figure()
        fig.add_bar(name="Baseline", x=models, y=[r[2] for r in rows],
                    marker=dict(color=P.SERIES[0], cornerradius=4), width=0.3,
                    text=[f"%{r[2]:.1f}" for r in rows], textposition="outside", cliponaxis=False,
                    hovertemplate="%{x} · Baseline: %%{y:.1f}<extra></extra>")
        fig.add_bar(name="LoRA ckpt-2 (Kasım)", x=models, y=[r[3] for r in rows],
                    marker=dict(color=P.SERIES[1], cornerradius=4), width=0.3,
                    text=[f"%{r[3]:.1f}" for r in rows], textposition="outside", cliponaxis=False,
                    hovertemplate="%{x} · LoRA: %%{y:.1f}<extra></extra>")
        target = rows[0][4]
        fig.add_hline(y=target, line_dash="dot", line_color=P.INK2,
                      annotation_text=f"Hedef KPI: %{target}", annotation_font_color=P.INK2)
        fig.update_layout(**P.PLOTLY_LAYOUT, barmode="group", bargap=0.35, height=360,
                          title=f"{metric} — baseline vs LoRA ara kontrol noktası",
                          yaxis_range=[0, 100])
        tab.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Halüsinasyon Oranı")
        hal_rows = [(lr["model"],
                     base[base["model"] == lr["model"]].iloc[0]["hallucination"],
                     lr["hallucination"]) for _, lr in lora.iterrows()]
        fig = go.Figure()
        fig.add_bar(name="Baseline", x=[r[0] for r in hal_rows], y=[r[1] for r in hal_rows],
                    marker=dict(color=P.SERIES[0], cornerradius=4), width=0.3,
                    text=[f"%{r[1]:.1f}" for r in hal_rows], textposition="outside", cliponaxis=False)
        fig.add_bar(name="LoRA ckpt-2 (Kasım)", x=[r[0] for r in hal_rows], y=[r[2] for r in hal_rows],
                    marker=dict(color=P.SERIES[1], cornerradius=4), width=0.3,
                    text=[f"%{r[2]:.1f}" for r in hal_rows], textposition="outside", cliponaxis=False)
        fig.add_hline(y=targets["hallucination_max"], line_dash="dot", line_color=P.INK2,
                      annotation_text=f"Hedef: < %{targets['hallucination_max']}", annotation_font_color=P.INK2)
        fig.update_layout(**P.PLOTLY_LAYOUT, barmode="group", bargap=0.35, height=320,
                          yaxis_range=[0, 10])
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with c2:
        st.subheader("Hata Kategorileri (ara ölçüm)")
        err = pd.DataFrame(bm["error_categories"]).sort_values("share")
        fig = go.Figure(go.Bar(
            x=err["share"], y=err["category"], orientation="h",
            marker=dict(color=P.SERIES[0], cornerradius=4), width=0.55,
            text=[f"%{v}" for v in err["share"]], textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: %%{x}<extra></extra>",
        ))
        fig.update_layout(**P.PLOTLY_LAYOUT, height=320, xaxis_range=[0, 40],
                          title="Hata payı (%) — veri seti v2 ve İP6 guardrail tasarımına girdi")
        fig.update_yaxes(showgrid=False)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.caption("Nihai model seçimi ve domain-adapte LLM v1: Aralık 2026 (İP3 kapanışı). "
               "KPI hedefleriyle nihai karşılaştırma KT2/KT3 raporlarında yayımlanacaktır.")
