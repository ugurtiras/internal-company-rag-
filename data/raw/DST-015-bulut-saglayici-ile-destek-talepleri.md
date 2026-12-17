---
doc_id: DST-015
baslik: Bulut Sağlayıcı ile Destek Talepleri
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Müşteri Destek
erisim: destek
versiyon: 1.0
yururluk_tarihi: 2025-05-26
---

# Bulut Sağlayıcı ile Destek Talepleri

## 1. Amaç ve kapsam
Bu doküman, müşteri ortamlarının çalıştığı dış bulut sağlayıcılarda destek talebi (vendor ticket) açılmasını ve takibini tanımlar. Destek L2/L3 ekipleri ve Altyapı çalışanları için geçerlidir. Teknik eskalasyon L2/L3 prosedürüne göre yürütülür (DST-003).

## 2. Talep açma ön koşulları
Dış sağlayıcıda talep açılmadan önce aşağıdaki bilgiler toplanır:
- Müşteri adı ve varsa müşteri ortamı referansı.
- Sorunun başlangıç zamanı, etkilenen bölge ve hizmet.
- Hata mesajı, istek kimliği (request-id) ve varsa ekran görüntüsü.
- Sorunun Penguin Cloud yapılandırmasından mı yoksa sağlayıcı hizmetinden mi kaynaklandığına dair ilk değerlendirme.

## 3. Öncelik eşlemesi
| Penguin önceliği | Dış sağlayıcı önceliği | Not |
|---|---|---|
| P1 | Kritik | Aynı anda telefonla da bildirilir |
| P2 | Yüksek | İş günü içinde takip edilir |
| P3 | Normal | Portal üzerinden |
| P4 | Düşük | Portal üzerinden |

Dış sağlayıcının yanıt süreleri Penguin Cloud'un müşteriye verdiği SLA taahhüdünden bağımsızdır; müşteriye dış sağlayıcı süresi taahhüt edilmez.

## 4. Takip ve iletişim
- Talep numarası ve açılan saat iç kayda işlenir; P1/P2 için her 30 dakikada bir durum kontrolü yapılır.
- Sağlayıcıdan gelen güncellemeler müşteriye aktarılmadan önce teknik olarak doğrulanır.
- Sağlayıcı kaynaklı olduğu doğrulanan sorunlarda müşteri bilgilendirmesi DST-006 ilkelerine göre yapılır.
- Sağlayıcıya müşteri verisi gönderilecekse veri en aza indirilir ve maskelenir (DST-014).

## 5. Kapanış
Talep, sağlayıcı tarafından çözüldüğü ve müşteri doğruladığı teyit edilince kapatılır. Kök neden dış sağlayıcı ise postmortem notuna eklenir (INFRA-012).

## 6. İletişim
Müşteri Destek: musteri-destek@penguincloud.example, Altyapı: infra@penguincloud.example
