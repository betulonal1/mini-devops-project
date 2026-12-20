# Bulut Platformu Seçimi

## Değerlendirme kriterleri
1. Ücretsiz plan ve kredi kartı gerektirmemesi (öğrenci projesi)
2. Dockerfile ile doğrudan deploy desteği
3. GitHub entegrasyonu ve otomatik deploy (CD) imkânı
4. HTTPS ve herkese açık adres
5. Kurulum kolaylığı

## Karşılaştırma

| Kriter | Render | Railway | Google Cloud Run |
|---|---|---|---|
| Ücretsiz kullanım | Ücretsiz web service planı | Sınırlı deneme kredisi | Ücretsiz kota var |
| Kredi kartı | Gerekmiyor | Deneme için gerekmiyor | Faturalandırma hesabı gerekiyor |
| Dockerfile desteği | Var | Var | Var |
| GitHub'dan otomatik deploy | Var | Var | Ek kurulum gerekiyor |
| HTTPS / herkese açık URL | Var (onrender.com) | Var | Var |
| Kurulum kolaylığı | Yüksek (web arayüzü) | Yüksek | Orta (gcloud, IAM ayarları) |

## Seçim: Render
Render; kredi kartı istemeyen ücretsiz planı, mevcut Dockerfile'ı doğrudan kullanabilmesi,
GitHub ile otomatik deploy desteği ve kolay kurulumu nedeniyle seçilmiştir.

## Bilinen sınırlamalar (ücretsiz plan)
- **Uyku modu:** 15 dakika trafik gelmezse servis uyur; ilk istekte açılması yaklaşık 1 dakika sürer.
- **Geçici dosya sistemi:** SQLite veritabanı servis yeniden başlatıldığında, uyuduğunda veya
  yeniden deploy edildiğinde sıfırlanır. Ders demosu için kabul edilebilir; kalıcı veri gerekirse
  yönetilen bir veritabanına (ör. PostgreSQL) geçilebilir.

## Deploy ayarları
- Runtime: Docker (repodaki `Dockerfile`)
- Plan: Free
- Port: Render'ın verdiği `PORT` ortam değişkeni (Dockerfile'daki Gunicorn komutu bunu kullanır)
- Ortam değişkeni: `SECRET_KEY` (Render üzerinde rastgele üretilir)

## Canlı adres
https://mini-devops-project-1liz.onrender.com
