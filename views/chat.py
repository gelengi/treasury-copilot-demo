import streamlit as st

from core.assistant import answer

EXAMPLES = [
    "YP net genel pozisyon / özkaynak oranı en fazla kaç olabilir?",
    "LCR hangi sıklıkla hesaplanır, asgari oranlar nedir?",
    "Limit aşımı durumunda hazine birimi ne yapmalı?",
    "Döviz swap işlemi pozisyon hesabında nasıl izlenir?",
    "VaR hangi varsayımlarla ölçülüyor?",
    "Bugün hava nasıl olacak?",
]


def render():
    st.title("Hazine Asistanı")
    st.caption("Soruları bilgi tabanından **kaynak göstererek** yanıtlar; dayanak bulamadığı soruları "
               "guardrail katmanı reddeder.")
    st.info(
        "**Prototip modu:** Yanıtlar şu an geri getirme (retrieval) + kural tabanlı üretim ile oluşturulur. "
        "Domain-adapte LLM entegrasyonu KT2 (Ocak 2027) kapsamında bu katmana bağlanacaktır — "
        "arayüz ve kaynak gösterme sözleşmesi aynı kalacaktır.",
        icon="🧪",
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    with st.expander("Örnek sorular", expanded=not st.session_state.chat_history):
        cols = st.columns(2)
        for i, ex in enumerate(EXAMPLES):
            if cols[i % 2].button(ex, key=f"ex_{i}", use_container_width=True):
                st.session_state.pending_query = ex

    query = st.chat_input("Hazine, likidite, mevzuat veya iç politika hakkında soru sorun...")
    if not query and "pending_query" in st.session_state:
        query = st.session_state.pop("pending_query")

    if query:
        st.session_state.chat_history.append(("user", query, None))
        res = answer(query)
        st.session_state.chat_history.append(("assistant", res["answer"], res))

    for role, text, res in st.session_state.chat_history:
        with st.chat_message(role):
            st.markdown(text)
            if res is not None:
                if res["status"] == "answered":
                    badge = f"🛡️ Guardrail: geçti · 🎯 Güven: %{res['confidence']*100:.0f} · ⏱️ {res['latency_s']*1000:.0f} ms"
                    st.caption(badge)
                    with st.expander(f"Kaynaklar ({len(res['citations'])})"):
                        for c in res["citations"]:
                            st.markdown(
                                f"**[{c['n']}]** {c['source']} — *{c['category']}* "
                                f"(`{c['id']}`, benzerlik {c['score']:.2f})"
                            )
                else:
                    st.caption(f"🛡️ Guardrail: **reddetti** — {res['guardrail']['reason']} · ⏱️ {res['latency_s']*1000:.0f} ms")
                st.caption(f"ℹ️ {res['disclaimer']}")
