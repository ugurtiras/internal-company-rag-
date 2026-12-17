---
doc_id: GUV-009
baslik: Zafiyet Yönetimi ve Yama Politikası
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Güvenlik ve BT
erisim: muhendislik
versiyon: 1.3
yururluk_tarihi: 2025-07-07
---

# Zafiyet Yönetimi ve Yama Politikası

## 1. Amaç ve kapsam
Bu politika, şirket sistemlerindeki ve müşteri ortamlarındaki güvenlik zafiyetlerinin tespit edilmesi, değerlendirilmesi ve yamalanmasını düzenler. Güvenlik ve BT ile Altyapı çalışanları için geçerlidir. Yama kaynaklı değişiklikler Değişiklik Yönetimi'ne tabidir (INFRA-003).

## 2. Tarama sıklığı
- Üretim ortamı ve internetten erişilebilir varlıklar **haftada bir** zafiyet taramasından geçirilir.
- Tüm sunucular, iş istasyonları ve kapsayıcı imajları **ayda bir** kapsamlı taranır.
- Yeni kurulan veya önemli ölçüde değiştirilen sistemler üretime alınmadan önce taranır.
- Yılda en az bir kez bağımsız sızma testi yaptırılır.

## 3. Önem derecesi ve yama süreleri
| Önem | Tanım | Kapatma hedefi |
|---|---|---|
| Kritik | Uzaktan sömürülebilir, veri kaybı veya yetki yükseltme | 7 gün |
| Yüksek | Önemli etki, koşullu sömürülebilirlik | 30 gün |
| Orta | Sınırlı etki | 90 gün |
| Düşük | Düşük risk, bilgilendirici | Sonraki bakım dönemi |

Süreler zafiyetin doğrulandığı tarihten itibaren başlar. Kritik zafiyet internetten erişilebilir bir sistemdeyse geçici azaltma önlemi 24 saat içinde uygulanır.

## 4. Yama süreci
1. Bulgu kaydedilir, çözüm sahibi atanır.
2. Test ortamında doğrulanır; geri alma planı hazırlanır.
3. Normal değişiklik için CAB onayı alınır (INFRA-003); acil zafiyetlerde acil değişiklik süreci kullanılır.
4. Yama sonrası doğrulama taraması yapılır ve kayıt kapatılır.

## 5. Risk kabulü
Yamanın uygulanamadığı durumlarda gerekçe, telafi edici önlemler ve süre yazılı olarak belirtilir; risk kabulü Güvenlik ve BT Müdürü ile ilgili sistem sahibi müdür tarafından onaylanır. Kritik zafiyet için risksiz erteleme yapılamaz.

## 6. Raporlama
Aylık zafiyet raporu; açık bulgular, geciken yamalar ve kapatma oranlarını içerir. Güvenlik Denetimi ve Uyumluluk Kontrolleri kapsamında kanıt olarak kullanılır (GUV-013).

## 7. İletişim
Güvenlik: guvenlik@penguincloud.example, Altyapı: infra@penguincloud.example
