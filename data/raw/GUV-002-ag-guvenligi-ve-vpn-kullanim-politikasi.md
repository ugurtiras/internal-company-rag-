---
doc_id: GUV-002
baslik: Ağ Güvenliği ve VPN Kullanım Politikası
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Güvenlik ve BT
erisim: tum_calisanlar
versiyon: 1.2
yururluk_tarihi: 2025-06-09
---

# Ağ Güvenliği ve VPN Kullanım Politikası

## 1. Amaç ve kapsam
Bu politika, şirket ağına, iç sistemlere ve müşteri ortamlarına yapılan ağ bağlantılarının güvenliğini ve VPN kullanım kurallarını belirler. Tüm çalışanlar, stajyerler ve dış hizmet sağlayıcılar için geçerlidir. Uzaktan çalışma koşulları IK-005'te, cihaz güvenliği kuralları GUV-001'dedir.

## 2. VPN kullanımı
- Ofis dışından şirket sistemlerine erişim **yalnızca şirket VPN'i** ile yapılır.
- VPN bağlantısında çok faktörlü doğrulama (MFA) zorunludur (GUV-001).
- Halka açık Wi-Fi ağlarında VPN kullanmadan şirket sistemlerine bağlanılamaz.
- Bölünmüş tünelleme (split tunneling) kullanılamaz; tüm iş trafiği VPN üzerinden akar.
- Kişisel cihazlardan VPN erişimi verilmez; yalnızca şirket cihazları kullanılır.

## 3. Ağ kullanım kuralları
- İş amaçlı olmayan yüksek bant genişliği kullanan yayın, indirme ve oyun trafiği engellenir.
- Bilinmeyen proxy, tünel veya uzak erişim araçları (VPN istemcisi dışında) kurulamaz ve kullanılamaz.
- Şüpheli bağlantılar ve beklenmeyen güvenlik uyarıları **1 saat içinde** Güvenlik ekibine bildirilir (GUV-001).
- Şirket internet erişimi üzerinden yapılan tüm trafik güvenlik cihazlarında kayıt altına alınır.

## 4. Dosya transferi ve cihaz bağlantısı
- Kurumsal dosyalar yalnızca onaylı kurumsal depolama ve e-posta sistemleri üzerinden paylaşılır.
- Harici USB ve taşınabilir disk kullanımı varsayılan olarak engellidir (GUV-001).
- Yönetim erişimi gerektiren ağ işlemleri yalnızca yetkili BT personeli tarafından yapılır (INFRA-013).

## 5. İhlal ve güvenlik olayı
Kural ihlali veya ağ kaynaklı bir güvenlik olayı şüphesinde çalışan, cihazı ağdan ayırır ve Güvenlik ekibine (guvenlik@penguincloud.example) bildirimde bulunur. Olay müdahalesi GUV-006'ya göre yürütülür.

## 6. İletişim
Güvenlik: guvenlik@penguincloud.example, BT Destek: bt-destek@penguincloud.example
