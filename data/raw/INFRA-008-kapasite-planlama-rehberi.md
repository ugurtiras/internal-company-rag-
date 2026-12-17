---
doc_id: INFRA-008
baslik: Kapasite Planlama Rehberi
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Altyapı
erisim: muhendislik
versiyon: 1.2
yururluk_tarihi: 2025-08-18
---

# Kapasite Planlama Rehberi

## 1. Amaç ve kapsam
Bu rehber, Penguin Cloud altyapısının ve müşteri ortamlarının kapasitesinin nasıl ölçüleceğini, tahmin edileceğini ve zamanında artırılacağını tanımlar. Tüm Altyapı çalışanları için geçerlidir. Maliyet etiketleme kuralları INFRA-015'tedir.

## 2. İzlenen kaynaklar
- CPU ve bellek kullanımı, düğüm başına ve küme genelinde.
- Disk doluluk oranı ve büyüme hızı.
- Ağ çıkış trafiği ve bağlantı sayısı.
- Veritabanı bağlantı havuzu, depolama alanı ve yavaş sorgu oranı.

Eşik değerleri İzleme ve Alarm Standartları'nda tanımlıdır (INFRA-006): CPU %85, disk %80 uyarı ve %90 kritik seviyesi kapasite incelemesini tetikler.

## 3. Tahmin yöntemi
1. Son 90 günün haftalık tepe kullanımı ve ortalama büyüme oranı hesaplanır.
2. Önümüzdeki 3 ay ve 12 ay için iki senaryo çıkarılır: normal büyüme ve kampanya/beklenen yeni müşteri etkisi.
3. Her kaynak için hedef doluluk üst sınırı %70 olarak alınır; bu sınırı aşacak kaynaklar için erken aksiyon planlanır.
4. Plan FIN-006'daki bütçe döngüsüyle uyumlu olacak şekilde Finans'a iletilir.

## 4. Ölçeklendirme kuralları
- Üretim kümelerinde yatay ölçeklendirme otomatik düğüm havuzlarıyla yapılır; düğüm ekleme talebi 2 iş günü içinde karşılanır.
- Depolama genişletmeleri bakım penceresinde planlanır (INFRA-003).
- Kapasite artışı gerektiren değişiklikler INFRA-002'deki deploy kurallarına göre uygulanır.
- Kapasite azaltma yalnızca 3 aylık tepe değerlerinin %40 altına düşen ve maliyet tasarrufu sağlayan kaynaklarda yapılır.

## 5. Raporlama
Kapasite raporu her çeyrekte SRE tarafından hazırlanır; tepe değerleri, tahminleri, planlanan artışları ve maliyet etkisini içerir. Kaynaklar INFRA-015'teki etiketlerle maliyet merkezine bağlanır ve aylık maliyet raporuyla karşılaştırılır.

## 6. İletişim
Altyapı: infra@penguincloud.example, Slack: #infra
