# Hafif Python 3.13 temel imajı
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_PATH=/app/data/tasks.db \
    PORT=8000

WORKDIR /app

# Önce sadece bağımlılıklar: kod değişse bile bu katman önbellekten gelir
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Uygulama kodu
COPY src/ ./src/

# Güvenlik: uygulama root olarak değil, sınırlı bir kullanıcıyla çalışır
RUN useradd --create-home appuser \
    && mkdir -p /app/data \
    && chown -R appuser /app/data
USER appuser

EXPOSE 8000

# Üretim sunucusu (Gunicorn) ile başlat
CMD ["sh", "-c", "gunicorn --chdir src --bind 0.0.0.0:${PORT} --workers 2 --access-logfile - app:app"]
