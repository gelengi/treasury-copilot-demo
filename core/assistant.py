"""Yanıt üretim katmanı — prototip modu.

Mevcut sürümde (v0.4.x) yanıtlar, geri getirilen bilgi tabanı parçalarından
kural tabanlı şablonlarla üretilir ve her cümle kaynağa bağlanır (%100 kaynak gösterme).
Domain-adapte LLM entegrasyonu İP3/İP4 tamamlandığında (KT2 — Ocak 2027) bu katmana
takılacaktır; arayüz sözleşmesi (answer / citations / guardrail) değişmeyecektir.
"""
import re
import time

from .retrieval import get_retriever

# Guardrail 1: alan dışı soru tespiti (basit anahtar sözcük + benzerlik eşiği)
MIN_SCORE = 0.16

OFF_DOMAIN_HINTS = [
    "hava durumu", "maç", "film", "yemek tarifi", "şarkı", "tatil", "burç",
]

DISCLAIMER = (
    "Bu yanıt, kurum bilgi tabanındaki dokümanlardan üretilmiştir ve yatırım tavsiyesi değildir. "
    "Nihai karar öncesinde ilgili politika dokümanının güncel sürümünü doğrulayınız."
)


def _first_sentences(text: str, n: int = 2) -> str:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(parts[:n])


def answer(query: str, top_k: int = 3) -> dict:
    t0 = time.perf_counter()
    q = query.strip()

    if any(h in q.lower() for h in OFF_DOMAIN_HINTS):
        return _refusal(q, t0, reason="Alan dışı soru (guardrail: konu filtresi)")

    hits = get_retriever().search(q, top_k=top_k)
    if not hits or hits[0]["score"] < MIN_SCORE:
        return _refusal(q, t0, reason="Bilgi tabanında yeterli dayanak bulunamadı (guardrail: benzerlik eşiği)")

    strong = [h for h in hits if h["score"] >= MIN_SCORE * 0.8]
    lines = []
    for i, h in enumerate(strong, start=1):
        lines.append(f"{_first_sentences(h['text'])} **[{i}]**")

    body = "\n\n".join(lines)
    citations = [
        {"n": i, "id": h["id"], "source": h["source"], "category": h["category"], "score": h["score"]}
        for i, h in enumerate(strong, start=1)
    ]
    elapsed = time.perf_counter() - t0
    confidence = min(0.95, 0.45 + hits[0]["score"])

    return {
        "status": "answered",
        "query": q,
        "answer": body,
        "citations": citations,
        "guardrail": {"passed": True, "checks": ["konu filtresi", "benzerlik eşiği", "kaynak zorunluluğu"]},
        "confidence": confidence,
        "latency_s": elapsed,
        "disclaimer": DISCLAIMER,
    }


def _refusal(q: str, t0: float, reason: str) -> dict:
    return {
        "status": "refused",
        "query": q,
        "answer": (
            "Bu soruya bilgi tabanındaki dokümanlarla desteklenen güvenilir bir yanıt veremiyorum. "
            "Treasury Copilot, yalnızca kaynak gösterebildiği konularda yanıt üretir (halüsinasyon kontrolü). "
            "Soruyu hazine, likidite, mevzuat veya iç politika kapsamında yeniden ifade edebilirsiniz."
        ),
        "citations": [],
        "guardrail": {"passed": False, "reason": reason},
        "confidence": 0.0,
        "latency_s": time.perf_counter() - t0,
        "disclaimer": DISCLAIMER,
    }
