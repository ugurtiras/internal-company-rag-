---
doc_id: DST-003
baslik: L2 ve L3 Teknik Destek Prosedürü
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Müşteri Destek
erisim: destek
versiyon: 1.3
yururluk_tarihi: 2025-06-23
---

# L2 ve L3 Teknik Destek Prosedürü

## 1. Amaç ve kapsam
Bu prosedür, L1'den aktarılan taleplerin L2 ve L3 seviyelerinde nasıl inceleneceğini ve çözüleceğini tanımlar. L2 teknik destek uzmanları, L3 kıdemli mühendisler ve Altyapı ile çalışan destek mühendisleri için geçerlidir. P1 eskalasyonu DST-004'te, L1 triage DST-002'dedir.

## 2. L2 teknik destek
- L2, talebi devraldığında müşteriye 30 dakika içinde sahiplenme bildirimi yapar.
- Log, metrik ve yapılandırma incelemesi yapar; müşteri ortamına erişim yalnızca talep numarasıyla ve yetkili kişi onayıyla yapılır (GUV-003).
- Müşteri ortamında değişiklik gerekiyorsa değişiklik planı müşteriye yazılı olarak onaylatılır; bakım gerektiren işler INFRA-003 penceresinde yapılır.
- Kök neden bulunamazsa veya altyapı kaynaklıysa talebi L3'e ya da ilgili Altyapı ekibine aktarır.

## 3. L3 ve Altyapı iş birliği
- L3; karmaşık hata ayıklama, veritabanı kurtarma, Kubernetes ve ağ sorunlarında derin teknik inceleme yapar.
- Üretim ortamını etkileyen durumlarda Altyapı ekibinde olay açılır ve #incidents kanalına yazılır (INFRA-004).
- P1 taleplerinde L2/L3 atamaları Destek Takım Lideri koordinasyonunda yapılır; çözüm yolu 1 saat içinde çıkmazsa talep Destek Müdürü'ne yükselir (DST-004).
- Güvenlik ihlali şüphesi varsa derhal Güvenlik ekibine bildirilir (GUV-006).

## 4. Süre takibi
| Öncelik | L2 sahiplenme | L3'e aktarım |
|---|---|---|
| P1 | 15 dakika | Derhal, eşzamanlı |
| P2 | 1 saat | 4 saat içinde |
| P3 | 8 saat | 2 iş günü içinde |
| P4 | 1 iş günü | Gerekirse |

## 5. Kapanış
Çözüm müşteri tarafından doğrulandıktan sonra talep kapatılır. Talep kaydına kök neden, uygulanan çözüm ve müşteri onayı yazılır. Tekrarlanan sorunlar için bilgi bankası maddesi oluşturulur veya güncellenir.

## 6. İletişim
Müşteri Destek: musteri-destek@penguincloud.example, Altyapı: infra@penguincloud.example
