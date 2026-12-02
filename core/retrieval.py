"""Hafif retrieval katmanı — demo ortamında TF-IDF (karakter n-gram, Türkçe'ye dayanıklı).

Üretim mimarisi (RAG Tasarım Dokümanı v1.0): çok dilli embedding + Qdrant hibrit arama.
Bu modül aynı arayüzü TF-IDF ile sağlar; İP4'te Qdrant arka ucuyla değiştirilecektir.
"""
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA = Path(__file__).resolve().parent.parent / "data"


class Retriever:
    def __init__(self):
        kb = json.loads((DATA / "knowledge_base.json").read_text(encoding="utf-8"))
        self.meta = kb["meta"]
        self.chunks = kb["chunks"]
        corpus = [c["source"] + " " + c["text"] for c in self.chunks]
        # Karakter n-gram: Türkçe ekleşme nedeniyle kelime bazlı TF-IDF'ten daha dayanıklı
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=1)
        self.matrix = self.vectorizer.fit_transform(corpus)

    def search(self, query: str, top_k: int = 3):
        qv = self.vectorizer.transform([query])
        sims = cosine_similarity(qv, self.matrix)[0]
        ranked = sims.argsort()[::-1][:top_k]
        return [
            {**self.chunks[i], "score": float(sims[i])}
            for i in ranked
        ]


_retriever = None


def get_retriever() -> Retriever:
    global _retriever
    if _retriever is None:
        _retriever = Retriever()
    return _retriever
