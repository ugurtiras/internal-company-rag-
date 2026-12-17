---
doc_id: INFRA-001
baslik: Altyapı Mimarisi Genel Bakış
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Altyapı
erisim: muhendislik
versiyon: 1.4
yururluk_tarihi: 2025-03-10
---

# Altyapı Mimarisi Genel Bakış

## 1. Amaç ve kapsam
Bu doküman, Penguin Cloud'un yönettiği iç sistemlerin ve müşteri ortamlarının temel mimarisini özetler. Tüm Altyapı çalışanları için geçerlidir. Ağ ve güvenlik duvarı ayrıntıları INFRA-013'te, depolama ve şifreleme standartları INFRA-014'tedir.

## 2. Bölgeler ve yüksek erişilebilirlik
- Birincil bölge İstanbul'dadır; ikincil bölge Trakya'daki ayrı bir veri merkezidir.
- Üretim hizmetleri iki bölgede yedekli çalışır; felaket durumunda geçiş INFRA-010'a göre yapılır.
- Müşteri ortamları mantıksal olarak ayrılır; aynı Kubernetes kümesinde çalışsalar bile ağ politikalarıyla izole edilir.

## 3. Katmanlar
| Katman | Bileşen | Sorumlu ekip |
|---|---|---|
| Kenar | API ağ geçidi, yük dengeleyici, WAF | Platform |
| Uygulama | Kubernetes kümeleri, servisler, iş zamanlayıcıları | Platform / SRE |
| Veri | Yönetilen veritabanları, nesne depolama, yedek kasası | Veri / SRE |
| İzleme | Grafana, PagerDuty, merkezi log toplama | SRE |
| Kimlik | Merkezi dizin, MFA, ayrıcalıklı erişim yönetimi | Güvenlik ve BT |

## 4. Ortamlar
- **Üretim (production):** Müşteri trafiğine açık ortam. Erişim yalnızca Platform ve SRE ekiplerine verilir (GUV-003).
- **Hazırlama (staging):** Üretim öncesi doğrulama ortamı; üretim verisi kullanılmaz.
- **Geliştirme ve test:** Geliştiricilerin kendi ortamlarıdır; erişim ekip lideri onayıyla verilir.

## 5. Değişiklik ilkeleri
- Altyapı bileşenleri kodla (IaC) tanımlanır; elle yapılan değişiklikler kayda geçirilir.
- Üretim değişiklikleri INFRA-002 ve INFRA-003'teki onay süreçlerine tabidir.
- Yeni bir bileşen eklenmeden önce ağ segmenti ve depolama şifreleme gereksinimleri değerlendirilir (INFRA-013, INFRA-014).

## 6. İletişim
Altyapı: infra@penguincloud.example, Slack: #infra
