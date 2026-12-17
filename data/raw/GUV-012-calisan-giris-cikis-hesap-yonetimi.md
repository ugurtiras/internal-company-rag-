---
doc_id: GUV-012
baslik: Çalışan Giriş-Çıkış Hesap Yönetimi
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Güvenlik ve BT
erisim: muhendislik
versiyon: 1.2
yururluk_tarihi: 2025-10-06
---

# Çalışan Giriş-Çıkış Hesap Yönetimi

## 1. Amaç ve kapsam
Bu doküman, çalışanların işe başlaması, görev değiştirmesi ve ayrılması süreçlerinde hesapların ve erişimlerin nasıl yönetileceğini tanımlar. İK, Güvenlik ve BT ile yöneticiler için geçerlidir. Oryantasyon adımları IK-001'de, çıkış süreci IK-011'dedir.

## 2. İşe giriş
1. İK, işe başlama tarihinden en az 3 iş günü önce Güvenlik ve BT'ye yeni çalışan bildirimini iletir.
2. BT, çalışanın departmanı ve rolüne göre temel hesapları (e-posta, İK Portalı, VPN, dizin hesabı) oluşturur.
3. Çalışan ilk gün MFA kurulumunu yapar ve cihazını teslim alır (IK-001).
4. Yönetici, role özel ek erişimleri ayrı talep olarak açar (GUV-003).

## 3. Görev değişikliği
Görev değiştiren çalışanın yeni rolüne ait erişimler yönetici onayıyla açılır; eski rolüne ait erişimler aynı gün kaldırılır. Ayrıcalıklı erişimler ayrıca gözden geçirilir ve gerekmiyorsa iptal edilir.

## 4. İşten ayrılma
1. İK, ayrılış tarihini ve son çalışma gününü BT'ye bildirir (IK-011).
2. Tüm erişimler **çıkış günü saat 18:00'e kadar** kapatılır (GUV-003).
3. E-posta ve dosya erişimleri yönetici tarafından belirlenen devir kişisine aktarılır; veri kaybı olmaması için 5 iş günü içinde yönetici onayıyla devir tamamlanır.
4. Çalışan, cihazlarını ve güvenlik kartlarını İK'ya iade eder; BT cihazları sıfırlar.
5. Ayrıcalıklı hesaplar, servis hesapları ve paylaşılan kaynaklardaki kişisel anahtarlar iptal edilir.

## 5. Acil çıkış
Güvenlik riski oluşturan acil ayrılışlarda erişimler İK veya Güvenlik ve BT Müdürü talebiyle derhal, iş günü beklenmeden kapatılır.

## 6. Kontrol ve kayıt
Aylık olarak aktif hesaplarla İK kayıtları karşılaştırılır; eşleşmeyen hesaplar incelenir. Giriş/çıkış kayıtları 12 ay saklanır. Erişim gözden geçirmeleri 3 ayda bir yapılır (GUV-003).

## 7. İletişim
Güvenlik: guvenlik@penguincloud.example, BT Destek: bt-destek@penguincloud.example, İK: ik@penguincloud.example
