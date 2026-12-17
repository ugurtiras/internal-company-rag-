---
doc_id: INFRA-015
baslik: Kaynak Etiketleme ve Maliyet Politikası
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Altyapı
erisim: muhendislik
versiyon: 1.1
yururluk_tarihi: 2025-06-30
---

# Kaynak Etiketleme ve Maliyet Politikası

## 1. Amaç ve kapsam
Bu politika, bulut ve veri merkezi kaynaklarının etiketlenmesini ve maliyetlerin departmanlara doğru şekilde yansıtılmasını düzenler. Altyapı ekibi ve kaynak talep eden tüm departmanlar için geçerlidir. Bütçe planlama süreci FIN-006'dadır.

## 2. Zorunlu etiketler
Her kaynak aşağıdaki etiketlerle oluşturulur:
| Etiket | Açıklama | Örnek |
|---|---|---|
| ortam | Kaynağın çalıştığı ortam | production, staging, test |
| departman | Maliyeti üstlenen departman | altyapi, destek, satis |
| proje | İş veya müşteri projesi kodu | PRJ-2025-014 |
| sahip | Kaynağın teknik sahibi | ekip veya kişi |
| maliyet_merkezi | Finans tarafından verilen kod | MM-410 |

Ek etiketler (müşteri, gizlilik sınıfı) ilgili kaynağa göre eklenebilir.

## 3. Oluşturma ve değişiklik kuralları
- Etiketsiz kaynak üretime alınamaz; otomasyon etiketsiz kaynak talebini reddeder.
- Mevcut kaynakların etiketleri her çeyrek gözden geçirilir.
- Kaynağın sahibi veya departmanı değiştiğinde etiket en geç 5 iş günü içinde güncellenir.
- Etiket standardına uymayan kaynaklar tespit edildiğinde Altyapı ekibi sorumlu ekibe yazılı bildirim yapar.

## 4. Maliyet görünürlüğü
- Finans, etiketlere göre aylık maliyet raporu üretir ve departman müdürlerine iletir.
- Bütçe aşımı riski görülen departmanlar Finans tarafından uyarılır (FIN-006).
- Paylaşılan altyapı maliyetleri kullanım oranına göre dağıtılır.
- Müşteriye faturalanan kaynaklar müşteri sözleşmesindeki kapsamla ilişkilendirilir.

## 5. Tasarruf ve israf
- 30 gün boyunca kullanılmayan test, hazırlama ve geliştirme kaynakları sahiplerine bildirilir; 5 iş günü içinde gerekçe verilmezse kapatılır.
- Rezerve kapasite ve indirimli taahhütler yalnızca Altyapı ve Finans ortak analiziyle alınır.
- Kapasite planlama kararları INFRA-008 ile uyumlu yürütülür.

## 6. İletişim
Altyapı: infra@penguincloud.example, Finans: finans@penguincloud.example
