import os
import sqlite3
from datetime import datetime

from flask import Flask, flash, g, redirect, render_template, request, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "gelistirme-anahtari")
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
            priority TEXT NOT NULL DEFAULT 'orta'
        )
        """
    )
    columns = {row[1] for row in db.execute("PRAGMA table_info(tasks)")}
    if "priority" not in columns:
        db.execute("ALTER TABLE tasks ADD COLUMN priority TEXT NOT NULL DEFAULT 'orta'")
    db.commit()
    db.close()


def parse_priority(value):
    """Formdan gelen önceliği doğrular; geçersizse varsayılanı (Orta) döndürür."""
    return value if value in PRIORITIES else DEFAULT_PRIORITY


@app.route("/")
def index():
    """Görevleri listeleme: en yeni görev en üstte."""
    tasks = get_db().execute(
        "SELECT * FROM tasks ORDER BY created_at DESC, id DESC"
    ).fetchall()
    return render_template("index.html", tasks=tasks, priorities=PRIORITIES)


@app.route("/tasks", methods=["POST"])
def add_task():
    """Görev ekleme: başlık zorunlu, açıklama isteğe bağlı, öncelik varsayılan Orta."""
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = parse_priority(request.form.get("priority", ""))

    if not title:
        flash("Görev başlığı boş olamaz.")
        return redirect(url_for("index"))

    db = get_db()
    db.execute(
        "INSERT INTO tasks (title, description, priority, created_at) VALUES (?, ?, ?, ?)",
        (title, description or None, priority, datetime.now().isoformat(timespec="seconds")),
    )
    db.commit()
    return redirect(url_for("index"))


@app.route("/tasks/<int:task_id>/toggle", methods=["POST"])
def toggle_task(task_id):
    """Görev tamamlama: tamamlandı / tamamlanmadı durumunu tersine çevirir."""
    db = get_db()
    db.execute("UPDATE tasks SET is_done = 1 - is_done WHERE id = ?", (task_id,))
    db.commit()
    return redirect(url_for("index"))


@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    """Görev silme: görevi veritabanından kalıcı olarak siler."""
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5001)
