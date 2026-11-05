# Mimari ve Veri Modeli

## Genel Mimari
Uygulama tek bir Flask servisinden oluşur. Sunucu tarafında HTML şablonları
(Jinja2) ile sayfa üretilir, veriler SQLite veritabanında tutulur.

```text
Kullanıcı (Tarayıcı)
        │  HTTP
        ▼
  Flask Uygulaması (src/app.py)
   ├── Route'lar (ekle / listele / tamamla / sil / health)
   └── Şablonlar (templates/)
        │
        ▼
  SQLite Veritabanı (tasks.db)
```

## CI/CD Akışı
```text
git push / pull request
        ▼
GitHub Actions → Testler (pytest)
        ▼
Docker image build
        ▼
Bulut platformuna deployment
        ▼
Canlı uygulama + /health kontrolü
```

## Veri Modeli – `tasks` tablosu

| Alan        | Tür      | Açıklama                          |
|-------------|----------|-----------------------------------|
| id          | INTEGER  | Birincil anahtar, otomatik artar  |
| title       | TEXT     | Görev başlığı (zorunlu)           |
| description | TEXT     | Açıklama (isteğe bağlı)           |
| is_done     | INTEGER  | 0 = tamamlanmadı, 1 = tamamlandı  |
| created_at  | TEXT     | Oluşturulma zamanı (ISO format)   |

## Route'lar

| Metot | Yol                      | Fonksiyon           |
|-------|--------------------------|---------------------|
| GET   | `/`                      | Görevleri listeleme |
| POST  | `/tasks`                 | Görev ekleme        |
| POST  | `/tasks/<id>/toggle`     | Görev tamamlama     |
| POST  | `/tasks/<id>/delete`     | Görev silme         |
| GET   | `/health`                | Sağlık kontrolü     |
