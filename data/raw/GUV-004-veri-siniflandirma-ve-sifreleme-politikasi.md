---
doc_id: GUV-004
baslik: Veri Sınıflandırma ve Şifreleme Politikası
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Güvenlik ve BT
erisim: tum_calisanlar
versiyon: 2.0
yururluk_tarihi: 2025-08-11
---

# Veri Sınıflandırma ve Şifreleme Politikası

## 1. Amaç ve kapsam
Bu politika, şirketin elindeki verilerin hassasiyetine göre sınıflandırılmasını, etiketlenmesini ve şifrelenmesini düzenler. Tüm çalışanlar için geçerlidir. Teknik depolama ve şifreleme standartları INFRA-014'te, kişisel verilerin işlenmesi HUK-004'tedir.

## 2. Veri sınıfları
| Sınıf | Tanım | Örnek |
|---|---|---|
| Genel | Paylaşılması serbest bilgi | Tanıtım, web sitesi içeriği |
| Dahili | Yalnızca çalışanlara açık bilgi | İç prosedürler, duyurular |
| Gizli | Sınırlı gruplarla paylaşılan ticari bilgi | Fiyat listeleri, sözleşmeler, ücret bantları |
| Kişisel / Özel | Kişisel veri veya müşteri verisi | Çalışan özlük bilgisi, müşteri verisi, erişim kayıtları |

Bir veri birden fazla sınıfa giriyorsa en yüksek hassasiyetli sınıf uygulanır.

## 3. Sınıflandırma ve etiketleme
- Yeni oluşturulan dosya, e-posta ve kayıtlar sınıfına göre etiketlenir; ekipler ortak çalışma alanlarında sınıf görünür olacak şekilde isimlendirme yapar.
- Gizli ve Kişisel/Özel veriler yalnızca yetkisi olan kişilerle ve onaylı sistemler üzerinden paylaşılır.
- Sınıflandırma, verinin sahibi olan departman tarafından belirlenir; şüphede kalınırsa Güvenlik ekibine danışılır.

## 4. Şifreleme gereksinimleri
- **Beklemede:** Gizli ve Kişisel/Özel veriler AES-256 ile şifrelenmiş sistemlerde saklanır (INFRA-014).
- **İletimde:** Tüm kurumsal sistem ve e-posta bağlantıları TLS 1.2 veya üzeri kullanır; şifresiz protokoller kullanılamaz.
- **Taşınabilir ortam:** Şifreli olmayan USB ve harici disklerde şirket verisi taşınamaz; kullanımı GUV-001'deki USB kurallarına tabidir.
- **Anahtar ve sertifika:** Sertifika ve anahtarlar merkezi sistemde yönetilir; kişiler kendi anahtarlarını paylaşamaz.

## 5. Yurt dışı aktarım ve saklama
Kişisel verilerin yurt dışına aktarımı yalnızca Hukuk onayıyla yapılır (HUK-004). Veriler amaç için gerekli süre boyunca saklanır; saklama süreleri ilgili politikalarda tanımlıdır (HUK-004, GUV-006).

## 6. İhlal bildirimi
Sınıflandırma veya şifreleme kuralı ihlali şüphesi **1 saat içinde** Güvenlik ekibine bildirilir (GUV-006).

## 7. İletişim
Güvenlik: guvenlik@penguincloud.example
