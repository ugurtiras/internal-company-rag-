---
doc_id: GUV-008
baslik: Güvenlik İzleme (SOC) Çalışma Prosedürü
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Güvenlik ve BT
erisim: muhendislik
versiyon: 1.2
yururluk_tarihi: 2025-11-17
---

# Güvenlik İzleme (SOC) Çalışma Prosedürü

## 1. Amaç ve kapsam
Bu prosedür, Güvenlik İzleme (SOC) ekibinin güvenlik olaylarını nasıl izleyeceğini, sınıflandıracağını ve müdahaleye yönlendireceğini tanımlar. Güvenlik ve BT çalışanları ile Altyapı nöbetçileri için geçerlidir. Olay müdahale adımları GUV-006'dadır.

## 2. İzleme kapsamı
SOC aşağıdaki kaynakları sürekli izler:
- Güvenlik duvarı ve VPN logları (INFRA-013).
- Kimlik doğrulama ve ayrıcalıklı hesap etkinlikleri.
- Uç nokta güvenlik (EDR) ve cihaz uyarıları.
- Bulut denetim günlükleri ve nesne depolama erişim kayıtları.
- Yönetilen müşteri ortamlarına ait güvenlik alarmları.

## 3. Alarm değerlendirme (triyaj)
1. Alarm doğrulanır; yanlış pozitif olup olmadığı kontrol edilir.
2. Etkilenen varlıklar, kullanıcılar ve veri kapsamı belirlenir.
3. Olay düşük, orta, yüksek veya kritik olarak sınıflandırılır.
4. Orta ve üzeri olaylarda olay yöneticisi atanır; kritik olaylarda GUV-006 adımları derhal başlatılır.

| Önem | İlk değerlendirme | Bildirim |
|---|---|---|
| Kritik | 15 dakika | Güvenlik ve BT Müdürü ve Genel Müdür Yardımcısı 1 saat içinde |
| Yüksek | 1 saat | Güvenlik ve BT Müdürü |
| Orta | 4 saat | Vardiya sorumlusu |
| Düşük | 1 iş günü | Kayıt yeterli |

## 4. Vardiya ve devir
Güvenlik İzleme kritik işlevler arasındadır (YON-005). Vardiya devrinde açık alarmlar, süren incelemeler ve son 24 saatte kapatılan olaylar yazılı olarak devredilir. Nöbetçi, kritik alarmları PagerDuty üzerinden yönlendirilen ilgili mühendise iletir.

## 5. Kayıt ve gizlilik
İnceleme notları, log parçaları ve karantina kayıtları olay numarasıyla saklanır. Olay kayıtları 5 yıl saklanır (GUV-006). Müşteri verisine erişim gerekiyorsa talep numarası kaydedilir (DST-014). SOC bulguları yalnızca yetkili personelle paylaşılır.

## 6. İletişim
Güvenlik: guvenlik@penguincloud.example
