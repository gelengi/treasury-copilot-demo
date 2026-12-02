import plotly.graph_objects as go
import streamlit as st

from core import palette as P

IP_STATUS = [
    ("İP1", "Gereksinim Analizi ve Kullanım Senaryoları", "Ağu–Eyl 2026", 100, "Tamamlandı"),
    ("İP2", "Finansal Bilgi Tabanı ve RAG Tasarımı", "Eyl–Eki 2026", 100, "Tamamlandı"),
    ("İP3", "LLM Seçimi ve Domain Adaptasyonu", "Kas–Ara 2026", 55, "Devam ediyor"),
    ("İP4", "RAG Pipeline ve Vektör DB Kurulumu", "Ara 2026–Oca 2027", 5, "Ön hazırlık"),
    ("İP5", "NL2SQL Sorgu Motoru", "Şub–Mar 2027", 0, "Başlamadı"),
    ("İP6", "Guardrails ve Halüsinasyon Kontrolü", "Mar–Nis 2027", 0, "Başlamadı"),
    ("İP7", "Regülasyon Uyum ve Güvenlik Testleri", "Nis–May 2027", 0, "Başlamadı"),
    ("İP8", "Asistan Arayüzü ve Dashboard Entegrasyonu", "May–Haz 2027", 0, "Başlamadı"),
    ("İP9", "Pilot Kullanım ve Kabul Testleri", "Haz–Tem 2027", 0, "Başlamadı"),
]

MILESTONES = [
    ("KT1", "Eki 2026", "Gereksinim dokümanı + değerlendirme veri seti v1", "Teslim edildi"),
    ("KT2", "Oca 2027", "Domain-adapte LLM + çalışan RAG pipeline", "Hazırlık sürüyor"),
    ("KT3", "Nis 2027", "NL2SQL + guardrail + iç benchmark raporu", "Planlandı"),
    ("KT4", "Haz 2027", "Güvenlik/uyum test raporu + entegre prototip", "Planlandı"),
    ("KT5", "Tem 2027", "Pilot sonuç + nihai rapor", "Planlandı"),
]


def render():
    st.title("Genel Bakış")
    st.caption("GLNG-005 · GenAI Destekli Akıllı Hazine Karar Asistanı (Treasury Copilot) · "
               "Deneysel Geliştirme · Ağustos 2026 – Temmuz 2027")

    genel = round(sum(r[3] for r in IP_STATUS) / len(IP_STATUS))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Genel İlerleme", f"%{genel}", "Plana uygun")
    c2.metric("Aktif İş Paketi", "İP3", "%55 — LoRA deneyleri")
    c3.metric("Kilometre Taşı", "KT1 ✓", "KT2: Ocak 2027")
    c4.metric("Prototip Sürümü", st.session_state.get("app_version", "v0.4.0"), "Kasım 2026")

    st.subheader("İş Paketi İlerlemesi")
    labels = [f"{r[0]} · {r[1]}" for r in IP_STATUS][::-1]
    values = [r[3] for r in IP_STATUS][::-1]
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h",
        marker=dict(color=P.SERIES[0], cornerradius=4),
        text=[f"%{v}" if v else "" for v in values],
        textposition="outside", cliponaxis=False,
        hovertemplate="%{y}<br>Tamamlanma: %%{x}<extra></extra>",
        width=0.55,
    ))
    fig.update_layout(**P.PLOTLY_LAYOUT, height=380, title="İş paketi tamamlanma oranı (%)")
    fig.update_xaxes(range=[0, 112], showgrid=True)
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.subheader("Kilometre Taşları")
    cols = st.columns(len(MILESTONES))
    for col, (kt, ay, desc, durum) in zip(cols, MILESTONES):
        ok = durum == "Teslim edildi"
        active = durum == "Hazırlık sürüyor"
        icon = "✅" if ok else ("🔵" if active else "⚪")
        col.markdown(
            f"**{icon} {kt}** · {ay}  \n"
            f"<span style='color:#666666;font-size:0.85em'>{desc}</span>  \n"
            f"<span style='font-size:0.85em'><b>{durum}</b></span>",
            unsafe_allow_html=True,
        )

    st.subheader("Hedef KPI'lar")
    k = st.columns(6)
    for col, (name, val) in zip(k, [
        ("NL2SQL doğruluk", "≥ %85"), ("Yanıt doğruluğu", "≥ %90"), ("Halüsinasyon", "< %2"),
        ("Kaynak gösterme", "%100"), ("Yanıt süresi", "< 5 sn"), ("Pilot memnuniyeti", "≥ %90"),
    ]):
        col.metric(name, val)
    st.caption("KPI'lar proje başvuru dokümanındaki hedeflerdir; güncel ölçümler Model Benchmark ekranındadır.")
