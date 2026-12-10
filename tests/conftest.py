import os
import sys
import tempfile

import pytest

# Testler src/app.py'yi bulabilsin
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

# app içe aktarılırken gerçek tasks.db yerine geçici bir dosya kullanılsın
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "import.db")

import app as app_module  # noqa: E402


@pytest.fixture
def app(tmp_path):
    """Her test için boş, geçici bir veritabanı hazırlar."""
    flask_app = app_module.app
    flask_app.config.update(TESTING=True, DATABASE=str(tmp_path / "test.db"))
    app_module.init_db()
    return flask_app


@pytest.fixture
def client(app):
    """Tarayıcı yerine geçen test istemcisi."""
    return app.test_client()
