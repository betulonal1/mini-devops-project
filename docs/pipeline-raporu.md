# CI/CD Pipeline Raporu

**Proje:** Görev Takip Uygulaması – Automated CI/CD Pipeline
**Hazırlayan:** Betül Önal
**Tarih:** 20.12.2026
**Canlı uygulama:** https://mini-devops-project-1liz.onrender.com
**Kanban panosu:** https://github.com/users/betulonal1/projects/1

## 1. Amaç
Basit bir Flask web uygulamasının test, build ve dağıtım süreçlerini otomatikleştirmek.
Kod `main` dalına girdiğinde, insan müdahalesi olmadan test edilip Docker image'ı
oluşturulur, buluta (Render) deploy edilir ve canlı ortamda doğrulanır.

## 2. Pipeline akışı

```mermaid
flowchart LR
    A[git push / Pull Request] --> B[1. Testler<br/>pytest]
    B --> C[2. Docker image build<br/>+ container kontrolü]
    C -->|sadece main| D[3. Render deploy hook]
    D --> E[/health ile<br/>yeni sürüm kontrolü]
    E --> F[Canlıda smoke test]
```

| Aşama | İş (job) | Ne yapar | Ne zaman çalışır | Ortalama süre |
|---|---|---|---|---|
| 1 | Testler (pytest) | Bağımlılıkları kurar, unit/entegrasyon testlerini çalıştırır | Her push ve PR | ~10–15 sn |
| 2 | Docker image build | Dockerfile ile image oluşturur, container'ı çalıştırıp sayfanın açıldığını kontrol eder | 1. aşama başarılıysa | ~15–20 sn |
| 3 | Render'a deploy (CD) | Render deploy hook'unu tetikler, `/health` üzerinden yeni commit'in yayında olduğunu bekler, canlıda smoke test çalıştırır | Sadece `main`'e push ve önceki aşamalar başarılıysa | ~35–40 sn |

Workflow dosyası: [`.github/workflows/ci.yml`](https://github.com/betulonal1/mini-devops-project/blob/main/.github/workflows/ci.yml)

## 3. Geliştirme akışı (Git)
1. Her özellik / düzeltme için `main`'den ayrı bir dal açılır (`feature/…`, `fix/…`, `docs/…`, `test/…`).
2. Değişiklik commit'lenip push edilir, Pull Request açılır. Commit ve PR, ilgili Kanban kartına `closes #N` ile bağlanır.
3. CI, PR üzerinde testleri ve Docker build'i çalıştırır; deploy aşaması PR'da **atlanır**.
4. Tüm kontroller yeşilse PR `main`'e birleştirilir, ilgili kart otomatik kapanır.
5. `main`'e gelen kod pipeline'ın tamamından geçer ve otomatik olarak canlıya çıkar.

## 4. Güvenlik ve yapılandırma
- **Gizli bilgiler koda yazılmaz.** `SECRET_KEY` Render'da ortam değişkeni, Render deploy hook URL'si GitHub Secret (`RENDER_DEPLOY_HOOK_URL`) olarak saklanır.
- Render'ın kendi otomatik deploy'u **kapalıdır**; deploy yalnızca testler geçtikten sonra GitHub Actions tarafından başlatılır.
- Container root olmayan bir kullanıcıyla çalışır; Gunicorn üretim sunucusu kullanılır.
- Uygulama güvenlik başlıkları (X-Frame-Options, X-Content-Type-Options, Referrer-Policy) gönderir ve form verilerini sunucu tarafında doğrular.

## 5. İzleme (monitoring) ve loglama
- **`/health`** endpoint'i uygulama ve veritabanı durumunu, yayındaki commit'i (`version`) JSON olarak döndürür. Render bunu health check olarak kullanır; sağlıksız sürüm yayına alınmaz.
- Görev ekleme/düzenleme/silme/durum değişikliği ve bulunamayan kayıt istekleri uygulama loguna, tüm HTTP istekleri Gunicorn erişim loguna yazılır. Loglar Render panelinde izlenir.
- CI'da başarısız olan her çalışma için GitHub e-posta bildirimi gönderir.

## 6. Sayısal özet
| Ölçüt | Değer |
|---|---|
| Birleştirilen Pull Request | 14 |
| Otomatik test (pytest) | 22 tests collected in 0.00s |
| Canlı ortam smoke test kontrolü | 13 |
| CI/CD çalışması (son 22) | 21 başarılı, 1 başarısız (%95 başarı) |
| `main` üzerinde başarılı pipeline (deploy dahil) | 10 |

## 7. Birleştirilen Pull Request'ler
| PR | Başlık | Tarih |
|---|---|---|
| [#27](https://github.com/betulonal1/mini-devops-project/pull/27) | Görev önceliği (Düşük / Orta / Yüksek) | 2026-12-06 |
| [#28](https://github.com/betulonal1/mini-devops-project/pull/28) | Son tarih ve gecikme uyarısı | 2026-12-10 |
| [#29](https://github.com/betulonal1/mini-devops-project/pull/29) | Görev düzenleme | 2026-12-10 |
| [#30](https://github.com/betulonal1/mini-devops-project/pull/30) | Unit testler ve GitHub Actions CI | 2026-12-10 |
| [#31](https://github.com/betulonal1/mini-devops-project/pull/31) | Filtreleme ve arama | 2026-12-16 |
| [#32](https://github.com/betulonal1/mini-devops-project/pull/32) | İstatistik paneli | 2026-12-16 |
| [#33](https://github.com/betulonal1/mini-devops-project/pull/33) | Docker ile containerization | 2026-12-20 |
| [#34](https://github.com/betulonal1/mini-devops-project/pull/34) | Bulut platformu seçimi: Render | 2026-12-20 |
| [#35](https://github.com/betulonal1/mini-devops-project/pull/35) | Cloud deployment: Render canlı link | 2026-12-20 |
| [#36](https://github.com/betulonal1/mini-devops-project/pull/36) | Health check ve logging | 2026-12-20 |
| [#37](https://github.com/betulonal1/mini-devops-project/pull/37) | Otomatik deploy (CD) | 2026-12-20 |
| [#38](https://github.com/betulonal1/mini-devops-project/pull/38) | Güvenlik ve iyileştirmeler | 2026-12-20 |
| [#39](https://github.com/betulonal1/mini-devops-project/pull/39) | Fonksiyonel testler ve son kontroller | 2026-12-20 |
| [#40](https://github.com/betulonal1/mini-devops-project/pull/40) | Eksik smoke test dosyası | 2026-12-20 |

## 8. Karşılaşılan sorunlar ve çözümler
| Sorun | Çözüm |
|---|---|
| Bilgisayarda iki GitHub hesabı olduğu için push 403 hatası verdi | Repo bazında kimlik doğrulama (`credential.helper`) ayarlandı |
| Otomasyon script'i olmayan bir dosyayı (Dockerfile) commit'e eklemeye çalışınca hiçbir dosya eklenmedi | Script yalnızca var olan dosyaları ekleyecek şekilde düzeltildi |
| Docker Desktop kapalıyken build "Docker API'ye bağlanılamadı" hatası verdi | Docker Desktop başlatıldı |
| Render başlangıçta `main`'e gelen her kodu testlere bakmadan deploy ediyordu | Render auto-deploy kapatıldı, deploy CI'dan deploy hook ile tetiklenecek şekilde değiştirildi |
| Deploy hook URL'si yanlışlıkla paylaşıldı | Render'da yeni hook üretildi, GitHub Secret güncellendi |
| GitHub Actions Node.js 20 eskime uyarısı | `actions/checkout@v5` ve `actions/setup-python@v6`'ya geçildi |
| Başlık uzunluğu yalnızca tarayıcıda (`maxlength`) kontrol ediliyordu | Sunucu tarafında doğrulama eklendi ve testlendi |
| Mac'te Python HTTPS sertifikalarını doğrulayamadı (smoke test) | Python'un `Install Certificates` komutu çalıştırıldı |
| `scripts/` klasörü commit'e girmediği için CI'daki smoke test dosyayı bulamadı | **Pipeline hatayı yakaladı**; dosya eklendi, otomasyon script'i düzeltildi |

## 9. Bilinen sınırlamalar
- Render ücretsiz planında servis 15 dakika trafik almazsa uyur; ilk istek ~1 dakika sürer.
- Ücretsiz planın dosya sistemi geçicidir; SQLite verileri yeniden başlatma/deploy sonrası sıfırlanır.

## 10. Öğrenilenler
- Küçük, ayrı PR'larla çalışmak hataları bulmayı ve geri almayı kolaylaştırıyor.
- Otomatik testler, her değişiklikte uygulamanın bozulmadığını saniyeler içinde doğruluyor.
- CI'ın deploy'dan önce gelmesi, hatalı kodun canlıya çıkmasını engelliyor; canlı smoke test ise deploy'un gerçekten çalıştığını kanıtlıyor.
- Docker sayesinde uygulama bilgisayarda, CI'da ve bulutta aynı şekilde çalışıyor.

## 11. Gelecek geliştirmeler
- Kalıcı veri için PostgreSQL gibi yönetilen bir veritabanına geçiş
- Canlıya çıkmadan önce ayrı bir test (staging) ortamı
- Kod kapsamı (coverage) ölçümü ve kod stili kontrolü (lint) adımları
- Kullanıcı girişi ile kişiye özel görev listeleri
