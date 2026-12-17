---
doc_id: DST-006
baslik: Planlı Bakım ve Kesinti Müşteri İletişimi
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Müşteri Destek
erisim: destek
versiyon: 1.3
yururluk_tarihi: 2025-11-17
---

# Planlı Bakım ve Kesinti Müşteri İletişimi

## 1. Amaç ve kapsam
Bu doküman, planlı bakımlar ve beklenmeyen kesintiler sırasında müşterilere nasıl bilgilendirme yapılacağını tanımlar. Tüm destek uzmanları ve vardiya liderleri için geçerlidir. Bakım penceresi kuralları INFRA-003'te, bakım duyurusunun hazırlanması INFRA-016'dadır.

## 2. Planlı bakım iletişimi
- Bakım duyurusu, bakımdan en az 5 iş günü önce durum sayfası, e-posta ve Destek Portalı üzerinden yayımlanır (INFRA-016).
- Bakımdan 1 iş günü önce hatırlatma yapılır; etkilenen paket ve müşteri listesi Altyapı'dan alınır.
- Bakım başladığında ve tamamlandığında durum sayfasında bildirim yayımlanır.
- Bakım penceresi aşılacaksa müşteriler pencere bitmeden en az 30 dakika önce bilgilendirilir (INFRA-003).

## 3. Beklenmeyen kesinti iletişimi
| Olay seviyesi | İlk müşteri bilgilendirmesi | Güncelleme sıklığı |
|---|---|---|
| SEV1 | 15 dakika içinde | 30 dakikada bir |
| SEV2 | 1 saat içinde | 30 dakikada bir |
| SEV3 | Gerekmez | — |

Müşteri bilgilendirmesini Destek ekibi durum sayfasından yapar; ilk metin taslağını Altyapı sağlar (INFRA-004). SEV1'de Kurumsal paket müşterilerinin Müşteri Başarı yöneticisi 30 dakika içinde bilgilendirilir (DST-004).

## 4. Mesaj ilkeleri
- Mesajda ne olduğu, hangi hizmetlerin etkilendiği, başlangıç zamanı ve bir sonraki güncelleme saati açıkça yazılır.
- Kök neden kesinleşmeden spekülasyon yapılmaz; bilinen bilgi ile tahmin ayrılır.
- Müşteri adları ve iç sistem bilgileri paylaşılmaz.
- Planlı bakım süreleri SLA erişilebilirlik hesabına dahil edilmez (INFRA-003).

## 5. Kapanış
Kesinti giderildiğinde durum sayfasında "Çözüldü" bildirimi yayımlanır; SEV1/SEV2 olaylarında 5 iş günü içinde hazırlanan postmortem özeti müşteriyle paylaşılabilecek şekilde anonimleştirilir (INFRA-012).

## 6. İletişim
Müşteri Destek: musteri-destek@penguincloud.example, Altyapı: infra@penguincloud.example
