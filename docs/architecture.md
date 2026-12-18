# Sistem Mimarisi

Kurum içi dokümantasyon için rol bazlı erişim kontrollü RAG (Retrieval-Augmented
Generation) soru-cevap sistemi. Bu doküman sistemin bileşenlerini, veri akışını ve
tasarım kararlarının gerekçelerini özetler. Teknoloji seçimlerinin karşılaştırması
[ADR-001](adr/001-tech-stack.md)'de, deney sonuçları [experiments.md](experiments.md)'dedir.

## 1. Genel bakış

```mermaid
flowchart LR
    subgraph Indeksleme["Indeksleme (offline)"]
        A[data/raw/*.md<br/>96 sentetik doküman] --> B[Ingestion<br/>front matter + erişim etiketi doğrulama]
        B --> C[Chunking<br/>başlık bazlı / sabit pencere]
        C --> D[Embedding<br/>multilingual-e5]
        D --> E[(Qdrant<br/>vektör + metadata)]
    end
    subgraph Sorgu["Soru-cevap (online)"]
        U[Kullanıcı<br/>departman + ek yetkiler] --> S[Kapsam çözümleme<br/>izinli etiketler]
        S --> R[Retrieval<br/>metadata filtresi + Python yeniden kontrol]
        E --> R
        R --> P[Prompt<br/>numaralı kaynaklar]
        P --> L[LLM<br/>Ollama · llama3.1:8b]
        L --> Y[Atıflı cevap [n]]
    end
```

Tüm bileşenler yerelde çalışır: dokümanlar ve sorular makineden çıkmaz (kurum içi
veri gizliliği), model sürümleri sabitlenebildiği için deneyler tekrarlanabilir.

## 2. Bileşenler

| Katman | Modül | Görev |
|---|---|---|
| Ingestion | `src/ingestion/` | Markdown + YAML front matter okur; `doc_id`, `erisim` vb. alanları doğrular. Geçersiz doküman indekslenmez, red raporuna yazılır. |
| Erişim modeli | `src/ingestion/access.py` | 9 erişim etiketi (`tum_calisanlar`, 7 departman, `ik_gizli`); kullanıcı kapsamını izinli etiket kümesine çevirir. |
| Chunking | `src/chunking/chunker.py` | `heading`: markdown bölümlerini bölmeden paketler; `fixed`: örtüşen kelime pencereleri (karşılaştırma için). |
| Embedding | `src/embeddings/` | `sentence-transformers` (varsayılan `intfloat/multilingual-e5-base`, E5 `query:`/`passage:` önekleri otomatik) ve bağımlılıksız `hashing` baz modeli. |
| Vektör DB | `src/vectordb/` | Qdrant (HTTP sunucu) ve testler için bellek içi store; ortak arayüz. Koleksiyon adı model + chunk ayarlarını içerir. |
| Retrieval | `src/retrieval/retriever.py` | Erişim filtreli benzerlik araması (fail-closed). |
| Lexical | `src/retrieval/bm25.py` | BM25 + Türkçe önek kökleme (F5) ve RRF ile hibrit birleştirme; deneylerde baz/alternatif yöntem. |
| Prompt | `src/prompts/templates.py` | Kaynakları `[1]`, `[2]` diye numaralar; model yalnızca kaynaklardan cevap verir, yoksa sabit "bilgi yok" cümlesini yazar. |
| LLM | `src/llm/ollama.py` | Ollama HTTP istemcisi; model config'ten seçilir. |
| Pipeline | `src/pipeline.py` | `index_documents()` ve `answer_question()` uçtan uca akış. |
| API / UI | `src/api/` | FastAPI: `/ask`, `/health`, `/access-labels` + tek sayfalık sohbet arayüzü. |
| Değerlendirme | `src/evaluation/`, `eval/` | Ground truth seti, doküman düzeyi metrikler (Hit@k, MRR, Recall@k), deney koşucusu. |

## 3. Erişim kontrolü (güvenlik tasarımı)

Kullanıcı yalnızca **herkese açık** + **kendi departmanı** + **açıkça verilmiş** etiketleri
görür. Hiçbir yetki örtük devralınmaz (`yonetim` bile `ik_gizli`'yi göremez).

Kontrol iki kez uygulanır:

1. **Vektör DB filtresi:** arama sırasında `access_label ∈ izinli_etiketler` metadata filtresi.
2. **Python yeniden kontrolü:** dönen her sonuç tekrar süzülür.

Böylece vektör DB'deki bir hata veya eksik metadata alanı kısıtlı bir parçayı sızdıramaz
(fail-closed). Bilinmeyen departman veya etiket hata fırlatır; "her şeyi gör" moduna
düşülmez. Filtre LLM'den **önce** uygulandığı için model kısıtlı içeriği hiç görmez;
prompt injection ile "gizli dokümanı göster" denemesi bu katmanda etkisizdir
(prompt injection testleri ikinci yarıyıl kapsamındadır).

Deneylerde 178 sorunun tamamı kendi kullanıcı kapsamıyla soruldu; tüm konfigürasyonlarda
sızan parça sayısı **0**'dır.

## 4. Veri

- **Korpus:** Kurgusal "Penguin Cloud Teknoloji A.Ş." için 96 sentetik Türkçe doküman
  (8 departman: Destek, Finans, Güvenlik, Hukuk, İK, Altyapı, Satış, Yönetim). Dokümanlar
  birbirine çapraz referans verir (ör. DST-007 → FIN-007 → HUK-003), bu da çok dokümanlı
  soruları mümkün kılar.
- **Erişim dağılımı:** 28 herkese açık, 23 mühendislik, 16 destek, 10 satış, 7 finans,
  5 hukuk, 4 yönetim, 1 İK, 2 İK-gizli.
- **Ground truth:** `eval/ground_truth.jsonl` — 178 soru; her soru için soran kişinin
  departmanı, ilgili doküman(lar), referans cevap ve beklenen anahtar kelimeler.

| Tür | Adet | Amaç |
|---|---|---|
| factual | 156 | Tek dokümandan olgusal cevap (22'si günlük dille yazılmış paraphrase) |
| multi_doc | 6 | Birden fazla dokümanı birleştirme |
| unanswerable | 8 | Korpusta olmayan bilgi; model uydurmamalı |
| access_denied | 8 | Cevap yalnızca soranın göremediği dokümanda; sızmamalı |

Set otomatik doğrulanır (`tests/test_evaluation.py`): her ilgili doküman soran kişiye
görünür olmalı, erişim-engelli sorulardaki doküman görünmemeli ve 96 dokümanın tamamı en
az bir soruyla kapsanmalıdır.

## 5. Deney sonuçları (özet)

60 konfigürasyon (6 chunking × 5 embedding modeli × dense/BM25/hibrit) 178 soruyla
karşılaştırıldı; ayrıntılar [experiments.md](experiments.md)'de.

| Bulgu | Sonuç |
|---|---|
| En iyi embedding | bge-m3: MRR@10 0.952, günlük dille sorulmuş sorularda 0.932 |
| Varsayılan (CPU için denge) | multilingual-e5-base: MRR 0.936, ~3,5 kat daha hızlı indeksleme |
| Chunking | Başlık bazlı > sabit pencere (e5-base 0.936 vs 0.898–0.930) |
| BM25 | Birebir ifadede güçlü (0.926), günlük dilde zayıf (0.561) |
| Hibrit (RRF) | Zayıf modeli iyileştiriyor, güçlü modeli günlük dilde kötüleştiriyor → kullanılmadı |
| Erişim kontrolü | 60 × 178 sorguda 0 sızıntı |
| Skor eşiği | Cevaplanamaz soruları ayırmakta yetersiz → "bilgi yok" kararı LLM'de |

## 6. Önemli tasarım kararları

| Karar | Gerekçe |
|---|---|
| Framework yok (LangChain/LlamaIndex yerine düz Python) | Her aşama açık ve tezde savunulabilir; karşılaştırılacak bileşenler config ile değiştirilebilir. |
| Yerel embedding ve LLM | Kurum içi doküman dışarı çıkmaz; sürümler sabit, deney tekrarlanabilir. |
| Qdrant | Arama anında metadata filtresi (erişim kontrolü için şart), Docker ile kolay kurulum. |
| Koleksiyon adında model + chunk ayarı | Ayar değişince vektörler karışmaz, eski koleksiyon bozulmaz. |
| Doküman düzeyi metrik | Bir dokümanın birden çok parçası sonucu şişirmesin; ground truth doküman bazlıdır. |
| `hashing` ve BM25 baz modelleri | Nöral modellerin katkısını ölçmek için alt sınır; test ortamında indirme gerektirmez. |

## 7. Çalıştırma

```powershell
docker compose up --build                          # api + qdrant + ollama
python main.py index                               # dokümanları indeksle
python main.py ask "Yıllık izin kaç gün?" --department ik
python -m src.api                                  # http://127.0.0.1:8000
python eval/retrieval_experiments.py               # chunking/embedding karşılaştırması
python eval/benchmark_models.py                    # LLM karşılaştırması
```
