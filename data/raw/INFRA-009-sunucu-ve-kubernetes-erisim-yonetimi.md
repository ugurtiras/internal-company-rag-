---
doc_id: INFRA-009
baslik: Sunucu ve Kubernetes Erişim Yönetimi
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Altyapı
erisim: muhendislik
versiyon: 1.3
yururluk_tarihi: 2025-10-20
---

# Sunucu ve Kubernetes Erişim Yönetimi

## 1. Amaç ve kapsam
Bu doküman, sunuculara ve Kubernetes kümelerine erişimin nasıl talep edileceğini, verileceğini ve geri alınacağını teknik olarak açıklar. Altyapı ile Güvenlik ve BT çalışanları için geçerlidir. Genel erişim ilkeleri GUV-003'tedir.

## 2. Erişim yöntemleri
- **SSH:** Yalnızca atlama sunucusu (bastion) üzerinden, kişiye özel anahtarla yapılır. Parola ile SSH girişi kapalıdır.
- **Kubernetes:** `kubectl` erişimi kümeye ve namespace'e göre rol tabanlı yetkilendirme (RBAC) ile verilir.
- **Yönetim konsolları:** Bulut sağlayıcı konsoluna erişim MFA zorunlu merkezi kimlikle sağlanır.
- **Veritabanı:** Üretim veritabanlarına erişim yalnızca geçici yetkiyle ve Altyapı Müdürü onayıyla verilir.

## 3. Talep ve onay
1. Talep BT portalından açılır; talep sahibinin yöneticisi onaylar.
2. Sistem sahibi olan ilgili ekip lideri ikinci onayı verir (GUV-003).
3. Üretim ortamına erişim yalnızca Platform ve SRE ekiplerine verilir; diğer ekipler yalnızca geliştirme ve hazırlama ortamlarına erişebilir.
4. Erişim talebinde kaynak, gerekçe ve süre belirtilir.

## 4. Geçici ve acil erişim
- Acil durumlarda verilen geçici üretim erişimi en fazla **8 saat** geçerlidir ve süre sonunda otomatik kapanır (GUV-003).
- Gerekçe olay numarasıyla kaydedilir; olay sonrası erişim gözden geçirilir.
- Bakım öncesi geçici erişim, bakım penceresiyle (INFRA-003) sınırlıdır.

## 5. Anahtar ve kayıt yönetimi
- SSH anahtarları 12 ayda bir yenilenir; kullanılmayan hesaplar 3 aylık gözden geçirmede kapatılır.
- Tüm erişimler kubectl denetim günlükleri ve oturum kayıtlarıyla izlenir.
- Erişim kayıtları 12 ay saklanır.

## 6. Yasaklar
- Yetkilerin paylaşılması, ortak hesap kullanımı ve doğrudan üretim düğümlerine internetten erişim yasaktır.
- Küme yöneticisi (cluster-admin) yetkisi kalıcı olarak verilmez.

## 7. İletişim
Altyapı: infra@penguincloud.example, Güvenlik: guvenlik@penguincloud.example
