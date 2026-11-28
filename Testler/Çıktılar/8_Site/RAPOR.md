# Adım 8 — Streamlit sitesi

## Çalıştırma
```
# 1) sanal cihaz (gerçek cihaz yerine; hazır dersler + kayıtlı parmaklar)
cd Kodlar/firmware && pio run -e sim && .pio/build/sim/program --hazir ../../Testler/veri/sentetik_ogrenciler.csv
# 2) site (proje kökünde)
.venv/bin/streamlit run Kodlar/site/app.py
```
Gerçek cihazda: Mac `Yoklama-D1` ağına bağlanır, yan paneldeki adres `http://192.168.4.1` yapılır. Sayfa adres çubuğundan da seçilebilir: `?sayfa=Sınav`.

## Sayfalar
| Sayfa | İçerik |
|---|---|
| Yan panel | Cihaz adresi, bağlantı / saat / mod (canlı), **Saati eşitle**, **Oturumu bitir**; sanal cihazda "Parmağı okut" ve zaman ilerletme |
| Genel bakış | Cihaz ekranının (OLED + LED + buzzer) canlı aynası, son 25 olayın canlı akışı |
| Dersler | Ders listesi, ders ekleme / öğrenci listesi yükleme (CSV ya da yapıştır), öğrenci + parmak durumu |
| Kayıt Modu | Ders seç → başlat; canlı ilerleme (sıradaki öğrenci, adım, yeni / ortak / atlanan), atla, bitir |
| Ders Yoklama | Ders + tarih + **başlangıç saati** → başlat; canlı süre çubuğu (15 / 30 dk), sayaçlar, renkli tablo |
| Sınav | Ders + başlangıç + **satır × sütun** → başlat; giriş penceresi çubuğu, canlı **salon ızgarası**, tablo |
| Dosyalar ve raporlar | Ders klasöründeki dosyalar, tablo görünümü, **CSV ve Excel indirme**, devamsızlık grafiği |

Canlı bölümler `st.fragment(run_every=1)` ile her saniye yalnız kendini yeniler (sayfanın geri kalanı ve formlar etkilenmez). Cihaz yokken sayfalar çökmez, yan panelde "Cihaza bağlı değil" görünür.

## Testler
**32/32 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_haberlesme::test_baglanti_ve_durum | GEÇTİ |  |
| test_haberlesme::test_dersler_ve_ogrenciler | GEÇTİ |  |
| test_haberlesme::test_yoklama_canli_akis | GEÇTİ |  |
| test_haberlesme::test_otomatik_kapanis_ve_devamsizlik | GEÇTİ |  |
| test_haberlesme::test_sinav_koltuk | GEÇTİ |  |
| test_haberlesme::test_komut_hatalari | GEÇTİ |  |
| test_haberlesme::test_olay_sayfalama | GEÇTİ |  |
| test_haberlesme::test_cihaz_yokken_hata_firlatir | GEÇTİ |  |
| test_haberlesme::test_yeni_olaylar_ve_acilis | GEÇTİ |  |
| test_haberlesme::test_saat_gecersiz | GEÇTİ |  |
| test_haberlesme::test_ortak_ve_silme | GEÇTİ |  |
| test_haberlesme::test_erken_okutma_ve_tekrar_yoklama | GEÇTİ |  |
| test_haberlesme::test_baslatma_sinirlari | GEÇTİ |  |
| test_site::test_her_sayfa_acilir[Genel bakış] | GEÇTİ |  |
| test_site::test_her_sayfa_acilir[Dersler] | GEÇTİ |  |
| test_site::test_her_sayfa_acilir[Kayıt Modu] | GEÇTİ |  |
| test_site::test_her_sayfa_acilir[Ders Yoklama] | GEÇTİ |  |
| test_site::test_her_sayfa_acilir[Sınav] | GEÇTİ |  |
| test_site::test_her_sayfa_acilir[Dosyalar ve raporlar] | GEÇTİ |  |
| test_site::test_cihaz_yokken_cokmez | GEÇTİ |  |
| test_site::test_ders_ekle_formu | GEÇTİ |  |
| test_site::test_kayit_modu_baslat | GEÇTİ |  |
| test_site::test_yoklama_baslat_ve_canli_tablo | GEÇTİ |  |
| test_site::test_sinav_baslat_ve_salon | GEÇTİ |  |
| test_site::test_dosyalar_indirme | GEÇTİ |  |
| test_site::test_sinav_koltuk_yetersiz_uyarisi | GEÇTİ |  |
| test_site::test_saat_gecersiz_uyarisi | GEÇTİ |  |
| test_site::test_ders_ekle_isim_uyarisi_ve_silme | GEÇTİ |  |
| test_site::test_sensor_temizle_onayli | GEÇTİ |  |
| test_site::test_koyu_temada_tablo_yazisi_koyu | GEÇTİ |  |
| test_site::test_yoklama_ret_mesaji_gorunur | GEÇTİ |  |
| test_site::test_yoklama_acilis_geri_sayimi | GEÇTİ |  |

![pytest](pytest.png)

## Uçtan uca senaryo
| Senaryo adımı | Durum | Ayrıntı |
|---|---|---|
| Dersler sayfası: 2 ders listelenir | GEÇTİ |  |
| Kayıt Modu: 1. öğrenci kaydedildi, 2. öğrenci 2. okutmayı bekliyor | GEÇTİ | sıra 2/4, adım OKUT2 |
| Ders Yoklama: 15 geldi + 6 geç, tablo canlı | GEÇTİ | {'GELDI': 15, 'GEC_GELDI': 6, 'BEKLENIYOR': 9} |
| 30. dakikada otomatik kapanış | GEÇTİ | BEKLEME |
| Sınav başlatıldı (plan çakışması 0) | GEÇTİ | Sınav: BLM4021 2026-12-04 10:10, plan çakışması 0 |
| Sınav: 22 öğrenci, 22 farklı koltuk | GEÇTİ | 22 koltuk |
| Sitede çalışma hatası yok (Streamlit hata kutusu) | GEÇTİ |  |

![senaryo](senaryo.png)

## Ekran görüntüleri (başsız Chrome)
### Dersler
![](s1_dersler.png)
### Kayıt Modu
![](s2_kayit.png)
### Genel bakış — cihaz ekranı aynası ve canlı olaylar
![](s3_genel.png)
### Ders Yoklama (canlı)
![](s4_yoklama.png)
### Dosyalar ve raporlar (otomatik kapanıştan sonra)
![](s5_dosyalar.png)
### Sınav — canlı salon ızgarası
![](s6_sinav.png)
