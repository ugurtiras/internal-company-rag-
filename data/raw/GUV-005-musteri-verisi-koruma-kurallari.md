---
doc_id: GUV-005
baslik: Müşteri Verisi Koruma Kuralları
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Güvenlik ve BT
erisim: tum_calisanlar
versiyon: 1.3
yururluk_tarihi: 2025-10-13
---

# Müşteri Verisi Koruma Kuralları

## 1. Amaç ve kapsam
Bu kurallar, müşterilerin Penguin Cloud ortamlarında tuttuğu verilerin gizliliğini, bütünlüğünü ve erişilebilirliğini korumak için tüm çalışanların uyması gereken esasları belirler. Tüm çalışanlar için geçerlidir. KVKK çerçevesi HUK-004'te, Destek ekibine özel uygulama kuralları DST-014'tedir.

## 2. Temel ilkeler
- **Sahiplik müşteridedir:** Müşteri verisi müşteriye aittir; Penguin Cloud veriyi yalnızca sözleşme ve talep kapsamında işler (HUK-004).
- **Görev gereği erişim:** Çalışan, yalnızca üstlendiği görev için ve müşterinin destek talebi varsa müşteri verisine erişir.
- **En az yetki:** Erişim hakları rol bazlıdır ve düzenli gözden geçirilir.
- **Gizlilik:** Müşteri verisi ve iç yapılandırma bilgileri üçüncü kişilerle paylaşılmaz.

## 3. Erişim kuralları
- Müşteri ortamına erişim yalnızca geçerli bir destek talebi veya planlı görev numarası ile yapılır; kayıt altına alınır (GUV-003).
- Üretim ortamına erişim yetkisi yalnızca Platform, SRE ve görevlendirilmiş destek personeline verilir.
- Müşteri verisini içeren ekran görüntüsü, log veya dosyalar onaylı sistemler dışında saklanamaz.
- Müşteri ortamından alınan veriler test veya geliştirme ortamlarında kullanılamaz; test için anonimleştirilmiş veri kullanılır.

## 4. Veri paylaşımı ve üçüncü taraflar
- Müşteri verisi, alt yüklenici veya bulut sağlayıcı ile yalnızca sözleşmede belirtilen kapsamda paylaşılır (HUK-004).
- Hukuk, denetim veya resmi makam talepleri doğrudan karşılanmaz; Hukuk'a yönlendirilir (HUK-010).
- Müşteri adı ve verisi pazarlama malzemelerinde yalnızca yazılı onayla kullanılır (SAT-010).

## 5. Olay ve ihlal
Müşteri verisinin kaybolduğu, yetkisiz erişildiği veya yanlış paylaşıldığı durumlarda **1 saat içinde** Güvenlik'e bildirim yapılır. Müdahale ve yasal bildirim süreçleri GUV-006 ve HUK-004'e göre yürütülür.

## 6. İletişim
Güvenlik: guvenlik@penguincloud.example, Hukuk: hukuk@penguincloud.example
