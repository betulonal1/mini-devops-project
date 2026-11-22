import os
import sqlite3

from flask import Flask, g, render_template

app = Flask(__name__)
app.config["DATABASE"] = os.environ.get(
    "DATABASE_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.db"),
)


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
    """tasks tablosu yoksa oluşturur."""
    db = sqlite3.connect(app.config["DATABASE"])
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            is_done INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    db.commit()
    db.close()


@app.route("/")
def index():
    """Görevleri listeleme: en yeni görev en üstte."""
    tasks = get_db().execute(
        "SELECT * FROM tasks ORDER BY created_at DESC, id DESC"
    ).fetchall()
    return render_template("index.html", tasks=tasks)


init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5001)
