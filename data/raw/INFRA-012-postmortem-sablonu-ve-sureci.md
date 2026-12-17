---
doc_id: INFRA-012
baslik: Postmortem Şablonu ve Süreci
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Altyapı
erisim: muhendislik
versiyon: 1.2
yururluk_tarihi: 2025-11-10
---

# Postmortem Şablonu ve Süreci

## 1. Amaç ve kapsam
Bu doküman, SEV1 ve SEV2 olaylarından sonra yapılan olay sonrası incelemenin (postmortem) nasıl yazılacağını ve takip edileceğini tanımlar. Tüm Altyapı çalışanları için geçerlidir. Olay müdahale adımları INFRA-004'tedir.

## 2. Süreç
1. Olay kapandıktan sonra Olay Yöneticisi aynı gün içinde postmortem taslağını açar.
2. Rapor, olayın kapanmasından itibaren **5 iş günü içinde** tamamlanır (INFRA-004).
3. Altyapı Müdürü, Destek ve gerekiyorsa Güvenlik ve BT temsilcisi raporu inceler.
4. Aksiyonların sorumlusu ve teslim tarihi belirlenir; açık aksiyonlar haftalık Altyapı toplantısında takip edilir.

## 3. İlkeler
- İnceleme suçlamasız (blameless) yürütülür; amaç kişiyi cezalandırmak değil, sistemdeki zayıflığı düzeltmektir.
- Zaman çizelgesi yalnızca doğrulanmış kaynaklara dayanır: izleme verileri, loglar, #incidents kanalı ve olay kayıtları.
- Kök neden ile tetikleyici olay birbirinden ayrılır.
- Aksiyonlar mümkünse sistem, otomasyon veya kontrol listesi değişikliğine dönüştürülür.

## 4. Şablon
- **Başlık ve olay numarası:**
- **Seviye ve süre:** Başlangıç, tespit, müdahale, kapanış zamanları.
- **Özet:** 3–5 cümlede ne oldu ve etkisi.
- **Müşteri etkisi:** Etkilenen müşteri sayısı, hizmetler ve süre.
- **Zaman çizelgesi:** Saat saat tespit ve müdahale adımları.
- **Kök neden:** Teknik ve süreçsel nedenler.
- **Ne iyi gitti / ne kötü gitti:**
- **Aksiyonlar:** Sorumlu, tarih, öncelik.

## 5. Gizlilik ve saklama
Postmortem belgeleri ve olay kayıtları 5 yıl saklanır (GUV-006 ile uyumlu). Müşteri adları paylaşılan raporda anonimleştirilir.

## 6. İletişim
Altyapı: infra@penguincloud.example, Slack: #incidents
