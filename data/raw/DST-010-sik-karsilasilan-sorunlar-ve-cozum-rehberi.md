---
doc_id: DST-010
baslik: Sık Karşılaşılan Sorunlar ve Çözüm Rehberi
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Müşteri Destek
erisim: destek
versiyon: 1.5
yururluk_tarihi: 2025-09-01
---

# Sık Karşılaşılan Sorunlar ve Çözüm Rehberi

## 1. Amaç ve kapsam
Bu rehber, L1 destek uzmanlarının sık karşılaşılan sorunlarda uygulayacağı ilk çözüm adımlarını içerir. Tüm destek uzmanları için geçerlidir. Triage akışı DST-002'de, L2/L3 aktarımı DST-003'tedir.

## 2. Erişim ve hesap sorunları
- **Parola sıfırlama:** Kimlik doğrulama tamamlandıktan sonra müşteri portalından sıfırlama bağlantısı gönderilir; şifre telefonla söylenmez (DST-008).
- **MFA erişimi kaybı:** Yetkili kişi yazılı talebiyle MFA sıfırlama işlemi başlatılır; kayıt altına alınır.
- **Portal giriş sorunu:** Tarayıcı önbelleği ve kurumsal güvenlik duvarı kontrol edilir; sorun sürerse L2'ye aktarılır.

## 3. Hizmet ve performans sorunları
- **Yavaş yanıt:** Önce hizmet durum sayfası ve planlı bakım takvimi kontrol edilir (DST-006). Tek müşteriyi etkiliyorsa kaynak kullanımı L2 tarafından incelenir.
- **API hataları:** Hata kodu, zaman aralığı ve istek örneği istenir. %5 üzeri hata oranı tüm müşterileri etkiliyorsa bu P1/P2 olabilir; DST-001 öncelik matrisi uygulanır.
- **VPN bağlantısı:** Müşteri tarafında istemci sürümü, sertifika ve güvenlik duvarı kuralları kontrol edilir.

## 4. Yedekleme ve geri yükleme
- Yedek durumu müşterinin paketine göre kontrol edilir; Standart günlük, Gelişmiş 4 saatlik, Kurumsal saatlik anlık görüntü içerir (INFRA-007).
- Geri yükleme talebi kimlik doğrulaması ve yazılı onay sonrası L2'ye aktarılır (DST-008).
- Başarısız yedeklerde 24 saat içinde yeniden çalıştırma yapılır; iki ardışık başarısızlık kritik alarmdır (INFRA-006).

## 5. Güvenlik şüphesi
Şüpheli e-posta, yetkisiz erişim veya veri sızıntısı şüphesinde çözüm denenmez; derhal Güvenlik ekibine bildirilir (GUV-006). Bu tür talepler P1 olarak ele alınır.

## 6. Aktarım ölçütleri
Kök neden 30 dakika içinde bulunamıyorsa, müşteri verisinde değişiklik gerekiyorsa veya altyapı kaynaklıysa talep L2'ye aktarılır (DST-003).

## 7. İletişim
Müşteri Destek: musteri-destek@penguincloud.example
