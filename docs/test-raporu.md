# Test Raporu

Tarih: 20.12.2026 18:03

## 1. Birim ve entegrasyon testleri (pytest)
Uygulamanın tüm fonksiyonları her push ve pull request'te GitHub Actions'ta otomatik test edilir.

```
tests/test_app.py::test_ana_sayfa_bos_liste PASSED                       [  4%]
tests/test_app.py::test_gorev_ekleme PASSED                              [  9%]
tests/test_app.py::test_bos_baslikla_gorev_eklenemez PASSED              [ 13%]
tests/test_app.py::test_en_yeni_gorev_en_ustte PASSED                    [ 18%]
tests/test_app.py::test_gorev_tamamlama_ve_geri_alma PASSED              [ 22%]
tests/test_app.py::test_gorev_silme PASSED                               [ 27%]
tests/test_app.py::test_gorev_duzenleme PASSED                           [ 31%]
tests/test_app.py::test_olmayan_gorev_duzenlenemez_404 PASSED            [ 36%]
tests/test_app.py::test_gecersiz_oncelik_orta_kabul_edilir PASSED        [ 40%]
tests/test_app.py::test_son_tarih_dogrulama PASSED                       [ 45%]
tests/test_app.py::test_gecikme_kontrolu PASSED                          [ 50%]
tests/test_app.py::test_durum_filtresi PASSED                            [ 54%]
tests/test_app.py::test_oncelik_filtresi PASSED                          [ 59%]
tests/test_app.py::test_arama_ve_bos_sonuc PASSED                        [ 63%]
tests/test_app.py::test_istatistik_hesaplama PASSED                      [ 68%]
tests/test_app.py::test_bos_listede_istatistik_sifir PASSED              [ 72%]
tests/test_app.py::test_istatistik_paneli_sayfada PASSED                 [ 77%]
tests/test_app.py::test_health_endpoint PASSED                           [ 81%]
tests/test_app.py::test_islemler_loglaniyor PASSED                       [ 86%]
tests/test_app.py::test_guvenlik_basliklari PASSED                       [ 90%]
tests/test_app.py::test_cok_uzun_baslik_reddedilir PASSED                [ 95%]
tests/test_app.py::test_turkce_404_sayfasi PASSED                        [100%]
============================== 22 passed in 0.05s ==============================
```

## 2. Canlı ortam fonksiyonel testi (smoke test)
Adres: https://mini-devops-project-1liz.onrender.com

Script: [scripts/smoke_test.py](../scripts/smoke_test.py). Bu test her deploy sonrası CI/CD pipeline'ının son adımında da otomatik çalışır.

```
Hedef: https://mini-devops-project-1liz.onrender.com

✓ Health check: 200, status=ok (sürüm c449859)
✓ Ana sayfa açılıyor (listeleme ve istatistik paneli)
✓ Güvenlik başlıkları mevcut
✓ Çok uzun başlık reddediliyor
✓ Boş başlık reddediliyor
✓ Görev ekleme
✓ Arama ile görev bulunuyor
✓ Öncelik rozeti ve gecikme uyarısı gösteriliyor
✓ Görev tamamlama ve durum filtresi
✓ Görev düzenleme ve öncelik filtresi
✓ Görev silme
✓ Olmayan sayfa için Türkçe 404

Sonuç: 12/12 kontrol başarılı
```
