# Treasury Copilot — Demo Uygulaması (GLNG-005)

**GenAI Destekli Akıllı Hazine Karar Asistanı** projesinin (Gelengi Teknoloji Yazılım A.Ş., Konya Teknokent, GLNG-005) aylık ilerleme raporlarıyla eşlenen, çalıştırılabilir prototipidir. Her ay, ilgili rapordaki iş paketi çıktılarına karşılık gelen yeni bir sürüm yayımlanır (bkz. `CHANGELOG.md`).

> ⚠️ Tüm veriler **sentetik/temsilidir**; gerçek kurum verisi içermez. Yanıt üretimi şu an kural tabanlıdır (prototip modu); domain-adapte LLM entegrasyonu KT2 (Ocak 2027) kapsamındadır.

## Ekranlar

| Ekran | İçerik | İlgili İP |
|---|---|---|
| Genel Bakış | İş paketi ilerlemesi, kilometre taşları, KPI hedefleri | Tümü |
| Hazine Asistanı | Kaynak gösteren soru-cevap, guardrail rozetleri, güven skoru | İP2, İP6 |
| Bilgi Tabanı & RAG | Pipeline durumu, retrieval denemesi, doküman envanteri | İP2, İP4 |
| Model Benchmark | Baseline + LoRA kıyaslama grafikleri, hata analizi | İP3 |
| Yol Haritası & Sürümler | CHANGELOG, KT1 veri seti örnekleri, sürüm planı | — |

## Yerelde çalıştırma (Mac)

```bash
cd treasury-copilot-demo
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Tarayıcıda `http://localhost:8501` açılır.

## Maliyetsiz cloud yayını — Streamlit Community Cloud (önerilen)

1. [github.com](https://github.com) hesabı açın (ücretsiz) ve `treasury-copilot-demo` adında bir **public** repo oluşturun.
2. Bu klasörü repoya itin:
   ```bash
   cd treasury-copilot-demo
   git init && git add -A && git commit -m "v0.4.0 (Kasim 2026)"
   git branch -M main
   git remote add origin https://github.com/<kullanici>/treasury-copilot-demo.git
   git push -u origin main
   ```
3. [share.streamlit.io](https://share.streamlit.io) adresinde GitHub ile giriş yapın → **New app** → repo: `treasury-copilot-demo`, dosya: `app.py` → **Deploy**.
4. Uygulama `https://<kullanici>-treasury-copilot-demo.streamlit.app` benzeri kalıcı bir adreste ücretsiz yayında olur. Aylık sürümlerde `git push` yeterlidir; uygulama otomatik güncellenir.

Tüm veriler sentetik olduğundan public repo sakıncasızdır. Repo'yu private tutmak isterseniz alternatif: **Hugging Face Spaces** (ücretsiz, Streamlit SDK seçin, dosyaları yükleyin).

## Mimari notu

Demo, üretim mimarisinin (RAG Tasarım Dokümanı v1.0) hafif bir izdüşümüdür:

| Katman | Üretim | Demo |
|---|---|---|
| Embedding | Çok dilli embedding modeli | TF-IDF (char n-gram) |
| Vektör DB | Qdrant (hibrit arama) | Bellek içi matris |
| Üretim (generation) | Domain-adapte LLM (LoRA) | Kural tabanlı şablon + zorunlu kaynak |
| Guardrail | Konu filtresi, benzerlik eşiği, kaynak zorunluluğu | Aynı sözleşme, basitleştirilmiş |

Arayüz sözleşmesi (answer / citations / guardrail / confidence) her iki ortamda aynıdır; LLM entegrasyonunda yalnızca `core/assistant.py` arka ucu değişecektir.
