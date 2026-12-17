---
doc_id: INFRA-011
baslik: Müşteri Ortamı Geçiş (Migration) Prosedürü
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Altyapı
erisim: muhendislik
versiyon: 1.5
yururluk_tarihi: 2025-12-08
---

# Müşteri Ortamı Geçiş (Migration) Prosedürü

## 1. Amaç ve kapsam
Bu prosedür, yeni müşterinin mevcut altyapısının Penguin Yönetilen Bulut ortamına veya bir bulut sağlayıcısından diğerine taşınmasını tanımlar. Tüm Altyapı çalışanları için geçerlidir. Satış tarafındaki planlama SAT-004'te, Destek tarafındaki onboarding DST-009'dadır.

## 2. Geçiş türleri
| Tür | Tanım | Tipik kesinti |
|---|---|---|
| Kesintisiz geçiş | Çalışan sistemler canlı taşınır | Yok veya saniyeler |
| Planlı kesintili geçiş | Bakım penceresinde taşınır | Pencere süresi kadar |
| Yeni kurulum | Müşteri sıfırdan kurulur, veri aktarılır | Yok |

## 3. Aşamalar
1. **Keşif:** Envanter, bağımlılıklar, ağ kuralları, veri hacmi ve lisanslar çıkarılır.
2. **Planlama:** Hedef mimari, geçiş sırası, bakım penceresi ve geri dönüş planı yazılır. Müşteri ve Satış ile birlikte onaylanır (SAT-004).
3. **Pilot:** Kritik olmayan bir bileşen hedef ortamda çalıştırılır ve doğrulanır.
4. **Geçiş:** Planlanan sırayla veri ve servisler aktarılır. Planlı kesintili geçişler Salı 02:00–05:00 bakım penceresinde yapılır (INFRA-003).
5. **Doğrulama:** Uygulama testleri, güvenlik taraması ve performans kontrolleri yapılır.
6. **Devir:** Müşteri yetkilisi geçişi onaylar; ortam Destek ekibine bildirilir (DST-009).

## 4. Güvenlik ve uyumluluk
- Aktarılan veriler TLS üzerinden taşınır ve hedefte şifreli olarak saklanır (INFRA-014).
- Müşteri ortamına erişim yalnızca geçiş için yetkilendirilmiş ekip tarafından, talep numarasıyla yapılır (GUV-003).
- Kişisel veri içeren geçişlerde Hukuk onayı alınır (HUK-004).

## 5. Geri dönüş planı
Geçiş sırasında kritik hata oluşursa müşteri ve Destek bilgilendirilir; kaynak sistem korunur, yazma işlemleri durdurulur ve planlanan geri dönüş adımları uygulanır.

## 6. Kayıt ve iletişim
Geçiş sonrası 3 iş günü içinde geçiş raporu hazırlanır (adımlar, süreler, karşılaşılan sorunlar). Altyapı: infra@penguincloud.example
