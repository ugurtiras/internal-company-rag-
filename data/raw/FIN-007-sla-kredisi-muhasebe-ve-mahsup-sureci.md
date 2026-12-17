---
doc_id: FIN-007
baslik: SLA Kredisi Muhasebe ve Mahsup Süreci
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Finans
erisim: finans
versiyon: 1.2
yururluk_tarihi: 2026-01-19
---

# SLA Kredisi Muhasebe ve Mahsup Süreci

## 1. Amaç ve kapsam
Bu doküman, müşteriye onaylanan SLA kredisinin Finans tarafından hesaplanması, muhasebeleştirilmesi ve faturaya mahsup edilmesini tanımlar. Yalnızca Finans ekibi, Hukuk ve yönetim ile paylaşılır. Talep alma süreci DST-007'de, kredi oranları HUK-003'tedir.

**Gizlilik:** Bu doküman yalnızca Finans, Hukuk ve yönetim ekibi ile paylaşılır.

## 2. Girdi ve doğrulama
Destek ekibi, doğrulanmış kesinti bilgisini ve müşteri talebini talep numarasıyla Finans'a iletir (DST-007). Finans aşağıdaki belgeleri kontrol eder:
- Müşteri talebinin kesintiyi izleyen 30 gün içinde açıldığına dair kayıt (HUK-003).
- Altyapı tarafından bildirilen kesinti süresi ve aylık erişilebilirlik oranı.
- Müşterinin paketi ve o aya ait aylık hizmet bedeli.
- Planlı bakım ve istisna kapsamındaki sürelerin hesaba katılmadığının teyidi.

## 3. Hesaplama
Kredi oranı, HUK-003'teki tabloya göre belirlenir: hedefin altında %99,0 ve üzeri %10, %98,0–%99,0 arası %25, %98,0 altı %50. Kredi, aylık hizmet bedeli üzerinden hesaplanır ve en fazla %50'sidir. Aynı ayda birden fazla kesinti olsa bile ayın toplam erişilebilirliğine göre tek kredi uygulanır.

Sözleşmede özel SLA şartı varsa oran Hukuk'un yazılı görüşüne göre uygulanır.

## 4. Muhasebe kaydı ve mahsup
- Onaylanan kredi, gelir düzeltmesi olarak kaydedilir.
- Kredi nakit olarak ödenmez; müşterinin bir sonraki faturasından düşülür (HUK-003).
- Mahsup, fatura üzerinde "SLA Kredisi" kalemi olarak ayrıca gösterilir.
- Talep reddedilirse ret gerekçesi kayda geçirilir ve Destek'e bildirilir.

## 5. Süre ve raporlama
Müşteriye sonuç, talebin alınmasından itibaren toplam 10 iş günü içinde bildirilir (DST-007). Finans, aylık SLA kredisi raporunu (talep sayısı, onaylanan kredi tutarı, ret sayısı) Hukuk ve yönetimle paylaşır.

## 6. İletişim
Finans: finans@penguincloud.example, Destek: musteri-destek@penguincloud.example
