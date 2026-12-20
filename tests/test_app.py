import sqlite3
from datetime import date

import app as app_module
from app import is_overdue, parse_due_date, parse_priority


def gorevler(app):
    """Veritabanındaki tüm görevleri (id sırasıyla) döndürür."""
    db = sqlite3.connect(app.config["DATABASE"])
    db.row_factory = sqlite3.Row
    rows = db.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    db.close()
    return rows


def ekle(client, title, **ekstra):
    """Test için form üzerinden görev ekler."""
    return client.post("/tasks", data={"title": title, **ekstra}, follow_redirects=True)


# ---------- Temel fonksiyonlar ----------

def test_ana_sayfa_bos_liste(client):
    cevap = client.get("/")
    assert cevap.status_code == 200
    assert "Henüz görev yok." in cevap.get_data(as_text=True)


def test_gorev_ekleme(client, app):
    cevap = ekle(client, "Rapor yaz", description="Hafta 4", priority="yuksek", due_date="2030-01-15")
    assert cevap.status_code == 200
    assert "Rapor yaz" in cevap.get_data(as_text=True)

    kayit = gorevler(app)[0]
    assert kayit["title"] == "Rapor yaz"
    assert kayit["description"] == "Hafta 4"
    assert kayit["priority"] == "yuksek"
    assert kayit["due_date"] == "2030-01-15"
    assert kayit["is_done"] == 0


def test_bos_baslikla_gorev_eklenemez(client, app):
    cevap = ekle(client, "   ")
    assert "Görev başlığı boş olamaz." in cevap.get_data(as_text=True)
    assert len(gorevler(app)) == 0


def test_en_yeni_gorev_en_ustte(client):
    ekle(client, "Birinci gorev")
    ekle(client, "Ikinci gorev")
    sayfa = client.get("/").get_data(as_text=True)
    assert sayfa.index("Ikinci gorev") < sayfa.index("Birinci gorev")


def test_gorev_tamamlama_ve_geri_alma(client, app):
    ekle(client, "Tamamlanacak")
    gorev_id = gorevler(app)[0]["id"]

    client.post(f"/tasks/{gorev_id}/toggle")
    assert gorevler(app)[0]["is_done"] == 1

    client.post(f"/tasks/{gorev_id}/toggle")
    assert gorevler(app)[0]["is_done"] == 0


def test_gorev_silme(client, app):
    ekle(client, "Silinecek")
    ekle(client, "Kalacak")
    silinecek_id = gorevler(app)[0]["id"]

    client.post(f"/tasks/{silinecek_id}/delete")
    kalanlar = [g["title"] for g in gorevler(app)]
    assert kalanlar == ["Kalacak"]


def test_gorev_duzenleme(client, app):
    ekle(client, "Eski baslik", priority="dusuk")
    gorev_id = gorevler(app)[0]["id"]

    client.post(
        f"/tasks/{gorev_id}/edit",
        data={"title": "Yeni baslik", "description": "", "priority": "yuksek", "due_date": "2030-02-01"},
    )
    kayit = gorevler(app)[0]
    assert kayit["title"] == "Yeni baslik"
    assert kayit["priority"] == "yuksek"
    assert kayit["due_date"] == "2030-02-01"


def test_olmayan_gorev_duzenlenemez_404(client):
    assert client.get("/tasks/9999/edit").status_code == 404


# ---------- Yardımcı fonksiyonlar ----------

def test_gecersiz_oncelik_orta_kabul_edilir():
    assert parse_priority("yuksek") == "yuksek"
    assert parse_priority("cok-acil") == "orta"
    assert parse_priority("") == "orta"


def test_son_tarih_dogrulama():
    assert parse_due_date("2030-01-15") == "2030-01-15"
    assert parse_due_date("") is None
    assert parse_due_date("31-12-2030") is None
    assert parse_due_date("2030-02-30") is None


def test_gecikme_kontrolu():
    bugun = date(2026, 12, 10)
    assert is_overdue("2026-12-09", is_done=0, today=bugun) is True    # dün, bitmemiş
    assert is_overdue("2026-12-10", is_done=0, today=bugun) is False   # bugün son gün
    assert is_overdue("2026-12-11", is_done=0, today=bugun) is False   # ileri tarih
    assert is_overdue("2026-12-09", is_done=1, today=bugun) is False   # tamamlanmış
    assert is_overdue(None, is_done=0, today=bugun) is False           # tarihsiz


# ---------- Filtreleme ve arama ----------

def test_durum_filtresi(client, app):
    ekle(client, "Acik gorev")
    ekle(client, "Biten gorev")
    biten_id = [g["id"] for g in gorevler(app) if g["title"] == "Biten gorev"][0]
    client.post(f"/tasks/{biten_id}/toggle")

    aktif = client.get("/?durum=aktif").get_data(as_text=True)
    assert "Acik gorev" in aktif and "Biten gorev" not in aktif

    tamamlanan = client.get("/?durum=tamamlanan").get_data(as_text=True)
    assert "Biten gorev" in tamamlanan and "Acik gorev" not in tamamlanan


def test_oncelik_filtresi(client):
    ekle(client, "Acil is", priority="yuksek")
    ekle(client, "Sakin is", priority="dusuk")
    sayfa = client.get("/?oncelik=yuksek").get_data(as_text=True)
    assert "Acil is" in sayfa and "Sakin is" not in sayfa


def test_arama_ve_bos_sonuc(client):
    ekle(client, "Docker kurulumu", description="Hafta 5")
    ekle(client, "Rapor yaz")
    sayfa = client.get("/?q=docker").get_data(as_text=True)
    assert "Docker kurulumu" in sayfa and "Rapor yaz" not in sayfa

    bos = client.get("/?q=olmayan-kelime").get_data(as_text=True)
    assert "Filtreye uyan görev bulunamadı." in bos


# ---------- İstatistik paneli ----------

def test_istatistik_hesaplama():
    from app import compute_stats
    bugun = date(2026, 12, 16)
    rows = [
        {"is_done": 1, "due_date": None},
        {"is_done": 0, "due_date": "2026-12-10"},   # gecikmiş
        {"is_done": 0, "due_date": "2026-12-20"},   # ileri tarih
        {"is_done": 1, "due_date": "2026-12-01"},   # tamamlanmış, gecikmiş sayılmaz
    ]
    assert compute_stats(rows, today=bugun) == {
        "total": 4, "done": 2, "active": 2, "overdue": 1, "percent": 50,
    }


def test_bos_listede_istatistik_sifir():
    from app import compute_stats
    assert compute_stats([]) == {"total": 0, "done": 0, "active": 0, "overdue": 0, "percent": 0}


def test_istatistik_paneli_sayfada(client, app):
    ekle(client, "Bir")
    ekle(client, "Iki")
    client.post(f"/tasks/{gorevler(app)[0]['id']}/toggle")
    sayfa = client.get("/?durum=aktif").get_data(as_text=True)
    assert "%50 tamamlandı" in sayfa


# ---------- Health check ve loglama ----------

def test_health_endpoint(client):
    cevap = client.get("/health")
    assert cevap.status_code == 200
    veri = cevap.get_json()
    assert veri["status"] == "ok"
    assert veri["database"] == "ok"
    assert "version" in veri


def test_islemler_loglaniyor(client, caplog):
    import logging
    with caplog.at_level(logging.INFO, logger="gorev-takip"):
        ekle(client, "Loglanacak gorev")
        client.get("/tasks/9999/edit")
    assert "Görev eklendi" in caplog.text
    assert "Bulunamayan görev istendi: id=9999" in caplog.text


# ---------- Güvenlik ve iyileştirmeler ----------

def test_guvenlik_basliklari(client):
    cevap = client.get("/")
    assert cevap.headers["X-Frame-Options"] == "DENY"
    assert cevap.headers["X-Content-Type-Options"] == "nosniff"
    assert cevap.headers["Referrer-Policy"] == "same-origin"


def test_cok_uzun_baslik_reddedilir(client, app):
    cevap = ekle(client, "a" * 201)
    assert "en fazla 200 karakter" in cevap.get_data(as_text=True)
    assert len(gorevler(app)) == 0


def test_turkce_404_sayfasi(client):
    cevap = client.get("/olmayan-sayfa")
    assert cevap.status_code == 404
    assert "bulunamadı" in cevap.get_data(as_text=True)
