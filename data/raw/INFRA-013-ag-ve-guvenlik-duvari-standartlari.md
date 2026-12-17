---
doc_id: INFRA-013
baslik: Ağ ve Güvenlik Duvarı Standartları
sirket: Penguin Cloud Teknoloji A.Ş.
departman: Altyapı
erisim: muhendislik
versiyon: 1.3
yururluk_tarihi: 2025-07-21
---

# Ağ ve Güvenlik Duvarı Standartları

## 1. Amaç ve kapsam
Bu doküman, veri merkezi ağının ve güvenlik duvarı kurallarının güvenli yapılandırılmasına ilişkin standartları belirler. Tüm Altyapı çalışanları için geçerlidir. Çalışanların VPN kullanımı ve uzaktan erişim kuralları GUV-002'dedir.

## 2. Ağ segmentasyonu
| Segment | Amaç | İnternet erişimi |
|---|---|---|
| Üretim | Müşteri hizmetleri ve veri katmanı | Yalnızca yayınlanan servisler |
| Yönetim | Sunucu, ağ ve izleme yönetimi | Yalnızca atlama sunucusu üzerinden |
| Kurumsal | Çalışan cihazları ve iç sistemler | Sınırlı, içerik filtreli |
| Konuk | Ziyaretçi ve toplantı ağları | İzole, iç ağa erişimsiz |

## 3. Güvenlik duvarı kuralları
- Varsayılan politika **reddet (deny)** olarak uygulanır; istisnalar gerekçe, kaynak, hedef, port ve süre ile talep edilir.
- Dışarıdan üretim ortamına yalnızca API ağ geçidi üzerinden HTTPS (443) trafiği kabul edilir.
- Yönetim erişimi (SSH, RDP, Kubernetes API) yalnızca atlama sunucusu ve VPN üzerinden yapılır.
- Veritabanı portları internetten tamamen kapalıdır.
- Çıkış (egress) trafiği izinli hedef listeleriyle sınırlandırılır; bilinmeyen dış bağlantılar uyarı üretir.

## 4. Değişiklik yönetimi
- Kalıcı firewall değişiklikleri Normal değişiklik olarak CAB onayına sunulur (INFRA-003).
- Acil kurallar (olay müdahalesi için) Olay Yöneticisi onayıyla açılabilir; 24 saat içinde gözden geçirilir ve kalıcı değilse kaldırılır.
- Her kuralda talep numarası ve son gözden geçirme tarihi bulunur.

## 5. İzleme ve doğrulama
- Yapılandırma aylık olarak denetlenir; kullanılmayan kurallar temizlenir.
- Ağ akış logları merkezi log sistemine gönderilir ve 90 gün saklanır (INFRA-006).
- Şüpheli trafik Güvenlik İzleme ekibine bildirilir (GUV-008).

## 6. İletişim
Altyapı: infra@penguincloud.example, Güvenlik: guvenlik@penguincloud.example
