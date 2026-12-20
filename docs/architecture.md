# Mimari ve Veri Modeli

## Genel Mimari
Uygulama tek bir Flask servisinden oluşur. Sayfalar sunucu tarafında Jinja2 şablonlarıyla
üretilir, veriler SQLite veritabanında tutulur. Üretimde uygulama Docker container içinde
Gunicorn ile çalışır ve Render üzerinde yayınlanır.

```text
Kullanıcı (Tarayıcı)
        │  HTTPS
        ▼
  Render (Docker container)
   └── Gunicorn (2 worker)
        └── Flask uygulaması (src/app.py)
             ├── Route'lar: listele/filtrele, ekle, düzenle, tamamla, sil, /health
             ├── Şablonlar (src/templates/: index, edit, 404)
             └── Loglama (uygulama + erişim logu)
        │
        ▼
  SQLite veritabanı (/app/data/tasks.db)
```

## CI/CD Akışı
```text
git push / pull request
        ▼
GitHub Actions → 1. Testler (pytest)
        ▼
2. Docker image build + container kontrolü
        ▼   (sadece main)
3. Render deploy hook → /health sürüm kontrolü → canlı smoke test
```
Ayrıntılar: [pipeline-raporu.md](pipeline-raporu.md)

## Veri Modeli – `tasks` tablosu

| Alan        | Tür      | Açıklama                                   |
|-------------|----------|--------------------------------------------|
| id          | INTEGER  | Birincil anahtar, otomatik artar           |
| title       | TEXT     | Görev başlığı (zorunlu, en fazla 200 karakter) |
| description | TEXT     | Açıklama (isteğe bağlı, en fazla 1000 karakter) |
| is_done     | INTEGER  | 0 = tamamlanmadı, 1 = tamamlandı           |
| created_at  | TEXT     | Oluşturulma zamanı (ISO format)            |
| priority    | TEXT     | `yuksek`, `orta` (varsayılan), `dusuk`     |
| due_date    | TEXT     | Son tarih (YYYY-AA-GG, isteğe bağlı)       |

Eski veritabanlarında eksik sütunlar uygulama açılırken otomatik eklenir.

## Route'lar

| Metot     | Yol                      | Fonksiyon                                   |
|-----------|--------------------------|---------------------------------------------|
| GET       | `/`                      | Listeleme, istatistik paneli, filtreleme ve arama |
| POST      | `/tasks`                 | Görev ekleme                                |
| GET, POST | `/tasks/<id>/edit`       | Görev düzenleme (form / kaydetme)           |
| POST      | `/tasks/<id>/toggle`     | Tamamlandı ↔ tamamlanmadı                   |
| POST      | `/tasks/<id>/delete`     | Görev silme                                 |
| GET       | `/health`                | Sağlık kontrolü (JSON: status, database, version) |

`/` filtre parametreleri: `durum` (tumu / aktif / tamamlanan), `oncelik` (tumu / yuksek / orta / dusuk), `q` (arama).

## Tasarım kararları
- **Sunucu tarafı şablonlar:** Ayrı bir frontend olmadan sade ve test edilebilir bir yapı.
- **SQLite:** Kurulum gerektirmeyen, tek dosyalık veritabanı; ders projesi için yeterli.
- **Parametreli SQL sorguları:** Tüm sorgularda `?` kullanılarak SQL injection önlenir.
- **Fonksiyonların ayrılması:** Doğrulama (`validate_task`, `parse_priority`, `parse_due_date`), hesaplama (`is_overdue`, `compute_stats`) ve sorgu oluşturma (`build_task_query`) ayrı fonksiyonlarda; bu sayede birim testleri kolay yazılır.
