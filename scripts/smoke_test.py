"""Canlı ortamda uçtan uca fonksiyonel test (smoke test).

Kullanım: python3 scripts/smoke_test.py [ADRES]
Test kendi oluşturduğu görevi en sonda siler.
"""
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from http.cookiejar import CookieJar

BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://mini-devops-project-1liz.onrender.com").rstrip("/")
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
sonuclar = []


def iste(yol, veri=None):
    """GET (veri yoksa) veya POST isteği gönderir; (durum, gövde, başlıklar) döndürür."""
    data = urllib.parse.urlencode(veri).encode() if veri is not None else None
    try:
        with opener.open(BASE + yol, data=data, timeout=90) as r:
            return r.status, r.read().decode("utf-8"), {k.lower(): v for k, v in r.headers.items()}
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8"), {k.lower(): v for k, v in e.headers.items()}


def kontrol(ad, kosul):
    sonuclar.append(bool(kosul))
    print(("✓" if kosul else "✗"), ad)


def gorev_idleri(govde):
    return set(re.findall(r"/tasks/(\d+)/edit", govde))


q = urllib.parse.quote
baslik = f"Smoke test {uuid.uuid4().hex[:8]}"
print(f"Hedef: {BASE}\n")

durum, govde, _ = iste("/health")
saglik = json.loads(govde) if durum == 200 else {}
kontrol(f"Health check: 200, status=ok (sürüm {saglik.get('version', '?')})", saglik.get("status") == "ok")

durum, govde, basliklar = iste("/")
kontrol("Ana sayfa açılıyor (listeleme ve istatistik paneli)", durum == 200 and "Görev Takip" in govde and "tamamlandı" in govde)
kontrol("Güvenlik başlıkları mevcut", basliklar.get("x-frame-options") == "DENY" and basliklar.get("x-content-type-options") == "nosniff")

durum, govde, _ = iste("/tasks", {"title": "a" * 201})
kontrol("Çok uzun başlık reddediliyor", "en fazla 200 karakter" in govde)

durum, govde, _ = iste("/tasks", {"title": "   "})
kontrol("Boş başlık reddediliyor", "Görev başlığı boş olamaz." in govde)

durum, govde, _ = iste("/tasks", {"title": baslik, "description": "Canlı ortam testi", "priority": "yuksek", "due_date": "2020-01-01"})
kontrol("Görev ekleme", durum == 200 and baslik in govde)

durum, govde, _ = iste("/?q=" + q(baslik))
idler = gorev_idleri(govde)
kontrol("Arama ile görev bulunuyor", len(idler) == 1)
gorev_id = next(iter(idler), None)
kontrol("Öncelik rozeti ve gecikme uyarısı gösteriliyor", "rozet oncelik-yuksek" in govde and "Gecikti" in govde)

if gorev_id:
    iste(f"/tasks/{gorev_id}/toggle", {})
    _, govde, _ = iste("/?durum=tamamlanan&q=" + q(baslik))
    _, aktif, _ = iste("/?durum=aktif&q=" + q(baslik))
    kontrol("Görev tamamlama ve durum filtresi", gorev_id in gorev_idleri(govde) and gorev_id not in gorev_idleri(aktif))

    yeni = baslik + " duzenlendi"
    iste(f"/tasks/{gorev_id}/edit", {"title": yeni, "description": "", "priority": "dusuk", "due_date": ""})
    _, govde, _ = iste("/?oncelik=dusuk&q=" + q(yeni))
    kontrol("Görev düzenleme ve öncelik filtresi", gorev_id in gorev_idleri(govde))

    iste(f"/tasks/{gorev_id}/delete", {})
    _, govde, _ = iste("/?q=" + q(baslik))
    kontrol("Görev silme", gorev_id not in gorev_idleri(govde))

durum, govde, _ = iste("/olmayan-sayfa")
kontrol("Olmayan sayfa için Türkçe 404", durum == 404 and "bulunamadı" in govde)

basarili = sum(sonuclar)
print(f"\nSonuç: {basarili}/{len(sonuclar)} kontrol başarılı")
sys.exit(0 if basarili == len(sonuclar) else 1)
