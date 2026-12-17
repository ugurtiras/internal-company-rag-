---
doc_id: INFRA-014
baslik: Depolama ve Veri Şifreleme Standartları
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Altyapı
erisim: muhendislik
versiyon: 1.2
yururluk_tarihi: 2025-09-22
---

# Depolama ve Veri Şifreleme Standartları

## 1. Amaç ve kapsam
Bu doküman, müşteri verilerinin ve şirket verilerinin depolanma biçimini, şifrelenmesini ve kullanım ömürlerini düzenler. Tüm Altyapı çalışanları için geçerlidir. Veri sınıfları ve kurumsal şifreleme kuralları GUV-004'te, yedekleme esasları INFRA-007'dedir.

## 2. Depolama türleri
| Tür | Kullanım | Örnek |
|---|---|---|
| Blok depolama | Veritabanı ve sanal makine diskleri | Yönetilen veritabanı birimleri |
| Nesne depolama | Dosya, yedek ve log arşivi | Müşteri yedek kovaları |
| Arşiv depolama | Uzun süreli saklama | 30 günü aşan yedekler |

Her müşteri verisi, paket tanımına uygun bölgede ve mantıksal olarak ayrılmış kaynaklarda tutulur.

## 3. Şifreleme gereksinimleri
- **Beklemede (at rest):** Tüm müşteri verisi, yedekler ve veritabanları AES-256 ile şifrelenir. Şifreleme varsayılan olarak açıktır ve kapatılamaz.
- **İletimde (in transit):** Servisler arası ve müşteriye açık tüm bağlantılar TLS 1.2 veya üzeri kullanır; eski protokoller devre dışıdır.
- **Anahtar yönetimi:** Anahtarlar merkezi anahtar yönetim hizmetinde tutulur; üretim anahtarlarına erişim yalnızca güvenlik rolüne verilir ve erişimler kayda geçer.
- **Disk şifreleme:** Çalışan cihazlarında disk şifreleme açık olmalıdır (GUV-001).

## 4. Veri ömrü ve silme
- Müşteri verisi sözleşme sona erdikten sonra en fazla 30 gün içinde iade edilir veya silinir (HUK-004).
- Silme işlemleri kayıt altına alınır; yedeklerdeki kopyalar saklama süresinin sonunda otomatik olarak temizlenir.
- Yedeklerin saklama süreleri INFRA-007'de tanımlıdır.

## 5. Uyumluluk ve istisna
Bu standartlardan istisna yalnızca Altyapı Müdürü ve Güvenlik ve BT Müdürü'nün ortak onayıyla, süreli ve gerekçeli olarak verilir. Veri sınıflandırması GUV-004'e göre yapılır.

## 6. İletişim
Altyapı: infra@penguincloud.example
