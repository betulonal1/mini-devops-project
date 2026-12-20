# Görev Takip Uygulaması – Automated CI/CD Pipeline

![CI](https://github.com/betulonal1/mini-devops-project/actions/workflows/ci.yml/badge.svg)

## Canlı Uygulama
🔗 **https://mini-devops-project-1liz.onrender.com**

Render üzerinde Docker ile çalışmaktadır. Ücretsiz plan nedeniyle uzun süre kullanılmazsa ilk açılış ~1 dakika sürebilir.

## Proje Tanımı
Bu proje, basit bir Flask web uygulamasının test, build ve dağıtım süreçlerini
Git, GitHub Actions, Docker ve bir bulut platformu kullanarak otomatikleştirmeyi
amaçlar. Uygulama, pipeline'ın üzerinde çalıştığı örnek bir görev listesi
uygulamasıdır.

## Temel Fonksiyonlar
1. **Görev ekleme** – Başlık ve isteğe bağlı açıklama ile yeni görev oluşturma
2. **Görevleri listeleme** – Tüm görevleri oluşturulma tarihine göre görüntüleme
3. **Görev tamamlama** – Görevi tamamlandı / tamamlanmadı olarak işaretleme
4. **Görev silme** – Görevi kalıcı olarak silme

## Fonksiyonel Gereksinimler
- **FR1:** Kullanıcı başlık (zorunlu) ve açıklama (isteğe bağlı) girerek görev ekleyebilmelidir. Boş başlıkla görev oluşturulamamalıdır.
- **FR2:** Tüm görevler, en yeni en üstte olacak şekilde listelenmelidir.
- **FR3:** Kullanıcı bir görevin durumunu tamamlandı / tamamlanmadı olarak değiştirebilmelidir.
- **FR4:** Kullanıcı bir görevi silebilmelidir.

## Fonksiyonel Olmayan Gereksinimler
- **NFR1:** Her push ve pull request'te otomatik testler çalışmalıdır.
- **NFR2:** Uygulama Docker container olarak çalışabilmelidir.
- **NFR3:** Uygulama bir bulut platformunda herkese açık URL ile erişilebilir olmalıdır.
- **NFR4:** Uygulama sağlık kontrolü (`/health`) ve loglama sağlamalıdır.

## Kullanılan Teknolojiler
Python 3, Flask, SQLite, pytest, Git, GitHub Actions, Docker, Render (bulut platformu)

## Proje Yapısı
```text
mini-devops-project/
├── src/
│   ├── app.py            # Flask uygulaması ve route'lar
│   └── templates/        # HTML şablonları
├── tests/                # Otomatik testler
├── docs/                 # Mimari ve test notları
├── .github/workflows/    # GitHub Actions CI/CD
├── Dockerfile
├── requirements.txt
└── README.md
```

## Kurulum ve Çalıştırma
```bash
git clone https://github.com/betulonal1/mini-devops-project.git
cd mini-devops-project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python src/app.py
```

Uygulama açıldıktan sonra tarayıcıda **http://127.0.0.1:5001** adresine gidin.

## Docker ile Çalıştırma
```bash
docker build -t mini-devops-app .
docker run -d --name mini-devops-app -p 8080:8000 -v mini-devops-data:/app/data mini-devops-app
```
Uygulama **http://localhost:8080** adresinde açılır. Görevler `mini-devops-data` adlı Docker volume'ünde saklanır, container silinse de kaybolmaz.

## CI/CD Pipeline
Her push ve pull request'te GitHub Actions şu adımları çalıştırır:

1. **Testler:** pytest ile otomatik testler
2. **Docker image build:** image oluşturulur, container çalıştırılıp sayfa kontrol edilir
3. **Render'a deploy (CD):** sadece `main` dalında, ilk iki adım başarılıysa çalışır. Render deploy hook'u tetiklenir ve canlı sitenin `/health` adresinde yeni sürümün yayına çıktığı doğrulanır.

Render'da otomatik deploy kapalıdır; deploy yalnızca testler geçtiğinde GitHub Actions tarafından başlatılır. Render ayrıca `/health` adresini health check olarak kullanır.

## Testleri Çalıştırma
```bash
pip install -r requirements-dev.txt
pytest -v
```
Testler her push ve pull request'te GitHub Actions ile otomatik çalışır.

## Bağlantılar
- Kanban Panosu: https://github.com/users/betulonal1/projects/1
- **Canlı Uygulama:** https://mini-devops-project-1liz.onrender.com
- Mimari: [docs/architecture.md](docs/architecture.md)
- Bulut platformu seçimi: [docs/bulut-platformu.md](docs/bulut-platformu.md)
