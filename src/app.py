import logging
import os
import sqlite3
from datetime import date, datetime

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, url_for

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("gorev-takip")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "gelistirme-anahtari")
if "SECRET_KEY" not in os.environ:
    logger.warning("SECRET_KEY ortam değişkeni tanımlı değil; geliştirme anahtarı kullanılıyor.")
app.config["DATABASE"] = os.environ.get(
    "DATABASE_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.db"),
)

# Öncelik seviyeleri: veritabanındaki değer -> ekranda görünen ad
PRIORITIES = {"yuksek": "Yüksek", "orta": "Orta", "dusuk": "Düşük"}
DEFAULT_PRIORITY = "orta"


def get_db():
    """Bu istek için veritabanı bağlantısını açar (zaten açıksa onu kullanır)."""
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    """İstek bitince veritabanı bağlantısını kapatır."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """tasks tablosunu oluşturur, eski veritabanlarına eksik sütunları ekler."""
    db = sqlite3.connect(app.config["DATABASE"])
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            is_done INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'orta',
            due_date TEXT
        )
        """
    )
    columns = {row[1] for row in db.execute("PRAGMA table_info(tasks)")}
    if "priority" not in columns:
        db.execute("ALTER TABLE tasks ADD COLUMN priority TEXT NOT NULL DEFAULT 'orta'")
    if "due_date" not in columns:
        db.execute("ALTER TABLE tasks ADD COLUMN due_date TEXT")
    db.commit()
    db.close()


TITLE_MAX = 200
DESCRIPTION_MAX = 1000


def validate_task(title, description):
    """Görev formunu sunucu tarafında doğrular; hata varsa mesajını, yoksa None döndürür."""
    if not title:
        return "Görev başlığı boş olamaz."
    if len(title) > TITLE_MAX:
        return f"Görev başlığı en fazla {TITLE_MAX} karakter olabilir."
    if len(description) > DESCRIPTION_MAX:
        return f"Açıklama en fazla {DESCRIPTION_MAX} karakter olabilir."
    return None


@app.after_request
def add_security_headers(response):
    """Temel güvenlik başlıkları."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


@app.errorhandler(404)
def not_found(error):
    """Türkçe 404 sayfası."""
    return render_template("404.html"), 404


def parse_priority(value):
    """Formdan gelen önceliği doğrular; geçersizse varsayılanı (Orta) döndürür."""
    return value if value in PRIORITIES else DEFAULT_PRIORITY


def parse_due_date(value):
    """Formdan gelen tarihi (YYYY-AA-GG) doğrular; boş veya geçersizse None döndürür."""
    value = (value or "").strip()
    if not value:
        return None
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        return None


def is_overdue(due_date, is_done, today=None):
    """Son tarihi geçmiş ve tamamlanmamış görevler gecikmiş sayılır."""
    if not due_date or is_done:
        return False
    today = today or date.today()
    return date.fromisoformat(due_date) < today


@app.template_filter("tr_tarih")
def tr_tarih(value):
    """'2026-12-06' -> '06.12.2026', '2026-12-06T20:43:00' -> '06.12.2026 20:43'."""
    if not value:
        return ""
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return value
    return dt.strftime("%d.%m.%Y %H:%M") if "T" in value else dt.strftime("%d.%m.%Y")


def compute_stats(rows, today=None):
    """Toplam, aktif, tamamlanan, geciken görev sayısını ve tamamlanma yüzdesini hesaplar."""
    total = len(rows)
    done = sum(1 for r in rows if r["is_done"])
    overdue = sum(1 for r in rows if is_overdue(r["due_date"], r["is_done"], today))
    percent = round(done * 100 / total) if total else 0
    return {"total": total, "done": done, "active": total - done, "overdue": overdue, "percent": percent}


STATUSES = {"tumu": "Tüm görevler", "aktif": "Aktif", "tamamlanan": "Tamamlanan"}


def build_task_query(status="tumu", priority="tumu", search=""):
    """Filtrelere göre SQL sorgusu ve parametrelerini hazırlar."""
    conditions, params = [], []
    if status == "aktif":
        conditions.append("is_done = 0")
    elif status == "tamamlanan":
        conditions.append("is_done = 1")
    if priority in PRIORITIES:
        conditions.append("priority = ?")
        params.append(priority)
    search = (search or "").strip()
    if search:
        conditions.append("(title LIKE ? OR description LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])

    sql = "SELECT * FROM tasks"
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY created_at DESC, id DESC"
    return sql, params


@app.route("/")
def index():
    """Görevleri listeleme: en yeni en üstte; durum, öncelik ve aramaya göre filtrelenebilir."""
    filters = {
        "durum": request.args.get("durum", "tumu"),
        "oncelik": request.args.get("oncelik", "tumu"),
        "q": request.args.get("q", "").strip(),
    }
    if filters["durum"] not in STATUSES:
        filters["durum"] = "tumu"
    if filters["oncelik"] not in PRIORITIES:
        filters["oncelik"] = "tumu"
    filters_active = filters != {"durum": "tumu", "oncelik": "tumu", "q": ""}

    sql, params = build_task_query(filters["durum"], filters["oncelik"], filters["q"])
    tasks = get_db().execute(sql, params).fetchall()
    stats = compute_stats(get_db().execute("SELECT is_done, due_date FROM tasks").fetchall())
    return render_template(
        "index.html",
        tasks=tasks,
        priorities=PRIORITIES,
        statuses=STATUSES,
        filters=filters,
        filters_active=filters_active,
        stats=stats,
        is_overdue=is_overdue,
    )


@app.route("/tasks", methods=["POST"])
def add_task():
    """Görev ekleme: başlık zorunlu; açıklama ve son tarih isteğe bağlı; öncelik varsayılan Orta."""
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = parse_priority(request.form.get("priority", ""))
    due_date = parse_due_date(request.form.get("due_date", ""))

    hata = validate_task(title, description)
    if hata:
        flash(hata)
        return redirect(url_for("index"))

    db = get_db()
    db.execute(
        "INSERT INTO tasks (title, description, priority, due_date, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (
            title,
            description or None,
            priority,
            due_date,
            datetime.now().isoformat(timespec="seconds"),
        ),
    )
    db.commit()
    logger.info("Görev eklendi: %r (öncelik=%s, son tarih=%s)", title, priority, due_date)
    return redirect(url_for("index"))


@app.route("/tasks/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    """Görev tamamlama: tamamlandı / tamamlanmadı durumunu tersine çevirir."""
    db = get_db()
    db.execute("UPDATE tasks SET is_done = 1 - is_done WHERE id = ?", (task_id,))
    db.commit()
    logger.info("Görev durumu değişti: id=%s", task_id)
    return redirect(url_for("index"))


@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    """Görev silme: görevi veritabanından kalıcı olarak siler."""
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    logger.info("Görev silindi: id=%s", task_id)
    return redirect(url_for("index"))


def get_task_or_404(task_id):
    """Görevi getirir; yoksa 404 (bulunamadı) hatası verir."""
    task = get_db().execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if task is None:
        logger.warning("Bulunamayan görev istendi: id=%s", task_id)
        abort(404)
    return task


@app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    """Görev düzenleme: başlık, açıklama, öncelik ve son tarih güncellenebilir."""
    task = get_task_or_404(task_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = parse_priority(request.form.get("priority", ""))
        due_date = parse_due_date(request.form.get("due_date", ""))

        hata = validate_task(title, description)
        if hata:
            flash(hata)
            return redirect(url_for("edit_task", task_id=task_id))

        db = get_db()
        db.execute(
            "UPDATE tasks SET title = ?, description = ?, priority = ?, due_date = ? WHERE id = ?",
            (title, description or None, priority, due_date, task_id),
        )
        db.commit()
        logger.info("Görev düzenlendi: id=%s", task_id)
        return redirect(url_for("index"))

    return render_template("edit.html", task=task, priorities=PRIORITIES)


@app.route("/health")
def health():
    """Sağlık kontrolü: uygulama ve veritabanı çalışıyor mu, hangi sürüm yayında?"""
    try:
        get_db().execute("SELECT 1").fetchone()
        db_status = "ok"
    except sqlite3.Error:
        logger.exception("Sağlık kontrolü: veritabanı hatası")
        db_status = "error"
    status = "ok" if db_status == "ok" else "error"
    body = jsonify(
        status=status,
        database=db_status,
        version=os.environ.get("RENDER_GIT_COMMIT", "local")[:7],
        time=datetime.now().isoformat(timespec="seconds"),
    )
    return body, (200 if status == "ok" else 503)


init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5001)
