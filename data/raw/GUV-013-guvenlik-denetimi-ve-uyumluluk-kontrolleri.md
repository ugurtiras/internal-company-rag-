---
doc_id: GUV-013
baslik: Güvenlik Denetimi ve Uyumluluk Kontrolleri
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Güvenlik ve BT
erisim: muhendislik
versiyon: 1.1
yururluk_tarihi: 2025-12-01
---

# Güvenlik Denetimi ve Uyumluluk Kontrolleri

## 1. Amaç ve kapsam
Bu doküman, şirketin bilgi güvenliği ve uyumluluk kontrollerinin planlanmasını, yürütülmesini ve bulguların takibini tanımlar. Güvenlik ve BT, Altyapı, Hukuk ve yöneticiler için geçerlidir. Mevzuat takvimi HUK-005'te, zafiyet kontrolleri GUV-009'dadır.

## 2. Denetim programı
- İç güvenlik denetimleri **yılda 2 kez** (ikinci ve dördüncü çeyrek) yapılır.
- Kritik tedarikçiler ve bulut sağlayıcılar yılda en az bir kez değerlendirilir (GUV-014).
- Uyumluluk gereksinimleri Hukuk tarafından belirlenir ve denetim kapsamına alınır (HUK-005).
- Yönetim, yılda bir denetim programının gözden geçirilmesini onaylar.

## 3. Kontrol alanları
| Alan | Örnek kontrol |
|---|---|
| Erişim yönetimi | Ayrıcalıklı hesap listesi, 3 aylık erişim gözden geçirmesi (GUV-003) |
| Kimlik doğrulama | MFA kullanım oranı, şifre politikası uyumu (GUV-001) |
| Veri koruma | Şifreleme, sınıflandırma, yedek geri yükleme testleri (INFRA-007, GUV-004) |
| İzleme ve kayıt | Log saklama süreleri, alarm kapsamı (INFRA-006, GUV-008) |
| Değişiklik ve olay | CAB kayıtları, postmortem takibi (INFRA-003, INFRA-012) |
| Tedarikçi | Güvenlik değerlendirme kayıtları (GUV-014) |

## 4. Denetim yürütme
Baş denetçi Güvenlik ve BT Müdürü tarafından atanır. Denetçiler bağımsız çalışır; kendi sorumlu oldukları kontrolü denetleyemez. Kanıtlar örnekleme yöntemiyle toplanır, bulgular risk seviyesine göre sınıflandırılır ve denetlenen birimle görüşülerek doğrulanır.

## 5. Bulgu takibi
| Risk | Kapatma hedefi |
|---|---|
| Yüksek | 30 gün |
| Orta | 60 gün |
| Düşük | 90 gün |

Her bulgu için düzeltici aksiyon, sorumlu ve tarih belirlenir. Kapatılan bulgular kanıtla doğrulanır; geciken aksiyonlar yönetim ekibine raporlanır (YON-006).

## 6. Raporlama
Denetim sonuç raporu yönetime ve ilgili müdürlere sunulur. Rapor, olay kayıtları ve denetim kanıtları 5 yıl saklanır.

## 7. İletişim
Güvenlik: guvenlik@penguincloud.example, Hukuk: hukuk@penguincloud.example
