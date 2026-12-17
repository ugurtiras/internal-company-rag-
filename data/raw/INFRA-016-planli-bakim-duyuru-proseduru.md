---
doc_id: INFRA-016
baslik: Planlı Bakım Duyuru Prosedürü
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Altyapı
erisim: muhendislik
versiyon: 1.2
yururluk_tarihi: 2025-10-27
---

# Planlı Bakım Duyuru Prosedürü

## 1. Amaç ve kapsam
Bu prosedür, müşteri hizmetlerini etkileyebilecek planlı bakımların duyurulması için hazırlık, onay ve iletişim adımlarını tanımlar. Altyapı ve Müşteri Destek ekipleri için geçerlidir. Bakım penceresi kuralları INFRA-003'te, müşteri iletişiminin uygulanması DST-006'dadır.

## 2. Duyuru öncesi hazırlık
1. Bakım talebi, etki analizi, yapılacak işler, süre ve geri dönüş planıyla Değişiklik Danışma Kurulu'na sunulur (INFRA-003).
2. Onaylanan bakım için hedef grup belirlenir: tüm müşteriler, belirli paket veya belirli müşteri listesi.
3. Duyuru metni Altyapı tarafından hazırlanır; Destek ekibi metni müşteri diline uygunluk açısından kontrol eder.
4. Duyuru, bakımdan **en az 5 iş günü önce** yayımlanır (INFRA-003).

## 3. Duyuru takvimi ve kanalları
| Zaman | Aksiyon | Kanal |
|---|---|---|
| En az 5 iş günü önce | İlk duyuru | Durum sayfası, e-posta, Destek Portalı |
| 1 iş günü önce | Hatırlatma | Durum sayfası, portal bildirimi |
| Bakım başlangıcında | Başladı bildirimi | Durum sayfası |
| Bakım bitiminde | Tamamlandı bildirimi | Durum sayfası, portal |

Bakım penceresinin aşılma ihtimali doğarsa müşteriler pencere bitmeden 30 dakika önce bilgilendirilir (INFRA-003).

## 4. Duyuru metni asgari içeriği
- Bakımın tarihi, başlangıç ve bitiş saati (yerel saat).
- Etkilenebilecek hizmetler ve beklenen kesinti süresi.
- Müşterinin bakım sırasında yapması veya yapmaması gerekenler.
- Bakım sırasında iletişim kanalı ve referans numarası.

## 5. Bakım sonrası
Bakım tamamlandığında Altyapı, sonucu ve varsa gecikmeleri Destek'e bildirir; Destek durum sayfasını güncelleyip müşteri bildirimini kapatır (DST-006). Planlı bakım süreleri SLA erişilebilirlik hesabına dahil edilmez (INFRA-003).

## 6. İletişim
Altyapı: infra@penguincloud.example, Destek: musteri-destek@penguincloud.example
