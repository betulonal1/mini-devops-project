# Görev Takip Uygulaması – Automated CI/CD Pipeline

![CI](https://github.com/betulonal1/mini-devops-project/actions/workflows/ci.yml/badge.svg)

## Canlı Uygulama
🔗 **https://mini-devops-project-1liz.onrender.com**

Render üzerinde Docker ile çalışmaktadır. Ücretsiz plan nedeniyle uzun süre kullanılmazsa ilk açılış ~1 dakika sürebilir.

## Proje Tanımı
Bu proje, bir Flask web uygulamasının test, build ve dağıtım süreçlerini Git, GitHub Actions,
Docker ve Render kullanarak otomatikleştirir. `main` dalına giren her değişiklik otomatik
olarak test edilir, Docker image'ı oluşturulur, buluta deploy edilir ve canlı ortamda doğrulanır.

## Temel Fonksiyonlar
1. **Görev ekleme** – başlık, açıklama, öncelik ve son tarih ile
2. **Görevleri listeleme** – en yeni en üstte
3. **Görev tamamlama** – tamamlandı / tamamlanmadı
4. **Görev silme** – onaylı
5. **Görev düzenleme** – tüm alanlar
6. **Öncelik** – Yüksek / Orta / Düşük, renkli rozet
7. **Son tarih ve gecikme uyarısı** – süresi geçen görevler "Gecikti" ile işaretlenir
8. **Filtreleme ve arama** – duruma, önceliğe göre ve başlık/açıklamada
9. **İstatistik paneli** – toplam, aktif, tamamlanan, geciken ve tamamlanma yüzdesi

## Fonksiyonel Gereksinimler
- **FR1:** Kullanıcı başlık (zorunlu, ≤200 karakter), açıklama (≤1000), öncelik ve isteğe bağlı son tarih ile görev ekleyebilmelidir.
- **FR2:** Görevler en yeni en üstte listelenmelidir.
- **FR3:** Görevin durumu tamamlandı / tamamlanmadı olarak değiştirilebilmelidir.
- **FR4:** Görev silinebilmelidir.
- **FR5:** Görevin tüm alanları düzenlenebilmelidir.
- **FR6:** Son tarihi geçmiş ve tamamlanmamış görevler işaretlenmelidir.
- **FR7:** Görevler duruma ve önceliğe göre filtrelenebilmeli, aranabilmelidir.
- **FR8:** Görevlerin genel durumu özet panelde gösterilmelidir.

## Fonksiyonel Olmayan Gereksinimler
- **NFR1:** Her push ve pull request'te otomatik testler çalışmalıdır.
- **NFR2:** Uygulama Docker container olarak çalışabilmelidir.
- **NFR3:** Uygulama bulutta herkese açık URL ile erişilebilir olmalıdır.
- **NFR4:** Uygulama sağlık kontrolü (`/health`) ve loglama sağlamalıdır.
- **NFR5:** Yalnızca testleri geçen kod otomatik olarak canlıya çıkmalıdır.
- **NFR6:** Gizli bilgiler koda yazılmamalı, girdiler sunucu tarafında doğrulanmalıdır.

## Kullanılan Teknolojiler
Python 3.13, Flask, SQLite, Gunicorn, pytest, Git, GitHub Actions, Docker, Render

## Proje Yapısı
```text
mini-devops-project/
├── src/
│   ├── app.py              # Flask uygulaması, route'lar, doğrulama, loglama
│   └── templates/          # index, edit ve 404 sayfaları
├── tests/                  # pytest testleri (22 tests collected in 0.00s)
├── scripts/
│   └── smoke_test.py       # Canlı ortam fonksiyonel testi
├── docs/                   # Mimari, bulut seçimi, test ve pipeline raporları
├── .github/workflows/ci.yml  # CI/CD pipeline
├── Dockerfile
├── requirements.txt / requirements-dev.txt
└── README.md
```

## Kurulum ve Çalıştırma (yerel)
```bash
git clone https://github.com/betulonal1/mini-devops-project.git
cd mini-devops-project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python src/app.py
```
Tarayıcıda **http://127.0.0.1:5001** adresine gidin.

## Docker ile Çalıştırma
```bash
docker build -t mini-devops-app .
docker run -d --name mini-devops-app -p 8080:8000 -v mini-devops-data:/app/data mini-devops-app
```
Uygulama **http://localhost:8080** adresinde açılır.

## CI/CD Pipeline
1. **Testler:** pytest ile otomatik testler
2. **Docker image build:** image oluşturulur, container çalıştırılıp kontrol edilir
3. **Render'a deploy (CD):** yalnızca `main`'de ve önceki adımlar başarılıysa; deploy sonrası `/health` ile yeni sürüm doğrulanır ve canlıda smoke test çalışır

Ayrıntılar: [docs/pipeline-raporu.md](docs/pipeline-raporu.md)

## Testleri Çalıştırma
```bash
pip install -r requirements-dev.txt
pytest -v                                   # birim ve entegrasyon testleri
python3 scripts/smoke_test.py https://mini-devops-project-1liz.onrender.com       # canlı ortam testi
```

## Dokümantasyon ve Bağlantılar
- Kanban panosu: https://github.com/users/betulonal1/projects/1
- Mimari ve veri modeli: [docs/architecture.md](docs/architecture.md)
- Bulut platformu seçimi: [docs/bulut-platformu.md](docs/bulut-platformu.md)
- Test raporu: [docs/test-raporu.md](docs/test-raporu.md)
- Pipeline raporu: [docs/pipeline-raporu.md](docs/pipeline-raporu.md)
- CI/CD çalışmaları: https://github.com/betulonal1/mini-devops-project/actions
