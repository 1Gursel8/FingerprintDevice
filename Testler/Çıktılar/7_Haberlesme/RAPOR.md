# Adım 7 — ESP32 ↔ Mac haberleşme altyapısı

## Ne yapıldı
- `lib/cekirdek/api.{h,cpp}`: HTTP JSON API (saf C++). Gelen istek → `Cihaz` durumu / komutu → JSON.
- `src/donanim/web.{h,cpp}`: ESP32 kendi Wi-Fi ağını açar (`Yoklama-D1`, WPA2, `192.168.4.1`), Arduino `WebServer` `loop()` içinde `handleClient()` ile çalışır (tek iş parçacığı: kilit gerekmez). Seri porttan da `GET /api/...` yazılabilir (donanım testleri için).
- `src/sim/sim_main.cpp`: Mac'te **sanal ESP32**: aynı çekirdek + aynı API + küçük HTTP sunucusu; sahte okutma, zaman ilerletme ve hız komutları.
- `Kodlar/site/cihaz_istemci.py`: Python istemcisi (Streamlit kullanacak). Canlı akış: son olay numarasını saklayıp yalnız yeni olayları çeker.
- Bulunan ve düzeltilen: sanal cihazda art arda iki sahte okutmada parmak "kalkmadan" değişiyordu; artık önce kaldırılıyor (gerçek sensör davranışı). `pio test` diğer ortamların derlemesini sildiği için pytest oturum başında sanal cihazı derliyor.

![mimari](mimari.png)

## API uçları
| Yöntem | Uç | İçerik |
|---|---|---|
| GET | /api/durum | saat, mod, sensör, ekran (OLED aynası), kayıt ilerlemesi, açık oturum sayaçları |
| GET | /api/olaylar?sonra=N | N'den sonraki en çok 100 olay — canlı akış |
| GET | /api/dersler | dersler + öğrenci / kayıtlı parmak sayısı |
| GET | /api/ogrenciler?ders=KOD | dersin öğrencileri ve şablon numaraları |
| GET | /api/tablo | açık ya da son yoklama / sınav tablosu (sınavda salon ve koltuklar) |
| GET | /api/dosyalar?ders=KOD | ders klasöründeki dosyalar |
| GET | /api/dosya?yol=/KOD/x.csv | dosyanın kendisi (CSV) — Excel/CSV indirme için |
| POST | /api/komut | ders_ekle, kayit_baslat/atla/bitir, yoklama_baslat, sinav_baslat, oturum_bitir, saat_ayarla |
| POST | /api/komut (yalnız sanal) | sahte_okut, zaman_ilerlet, hiz, sim_bilgi |


## Birim testleri (C++)
**7/7 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_durum | GEÇTİ |  |
| test_dersler_ogrenciler | GEÇTİ |  |
| test_yoklama_akisi | GEÇTİ |  |
| test_sinav_tablo | GEÇTİ |  |
| test_dosyalar | GEÇTİ |  |
| test_hatalar | GEÇTİ |  |
| test_ortak_kayit_gorunumu | GEÇTİ |  |

![birim](birim_testleri.png)

## Python ↔ sanal cihaz (gerçek HTTP)
**23/23 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_baglanti_ve_durum | GEÇTİ |  |
| test_dersler_ve_ogrenciler | GEÇTİ |  |
| test_yoklama_canli_akis | GEÇTİ |  |
| test_otomatik_kapanis_ve_devamsizlik | GEÇTİ |  |
| test_sinav_koltuk | GEÇTİ |  |
| test_komut_hatalari | GEÇTİ |  |
| test_olay_sayfalama | GEÇTİ |  |
| test_cihaz_yokken_hata_firlatir | GEÇTİ |  |
| test_yeni_olaylar_ve_acilis | GEÇTİ |  |
| test_saat_gecersiz | GEÇTİ |  |
| test_ortak_ve_silme | GEÇTİ |  |
| test_erken_okutma_ve_tekrar_yoklama | GEÇTİ |  |
| test_cihaz_yokken_cokmez | GEÇTİ |  |
| test_ders_ekle_formu | GEÇTİ |  |
| test_kayit_modu_baslat | GEÇTİ |  |
| test_yoklama_baslat_ve_canli_tablo | GEÇTİ |  |
| test_sinav_baslat_ve_salon | GEÇTİ |  |
| test_dosyalar_indirme | GEÇTİ |  |
| test_sinav_koltuk_yetersiz_uyarisi | GEÇTİ |  |
| test_saat_gecersiz_uyarisi | GEÇTİ |  |
| test_ders_ekle_isim_uyarisi_ve_silme | GEÇTİ |  |
| test_sensor_temizle_onayli | GEÇTİ |  |
| test_koyu_temada_tablo_yazisi_koyu | GEÇTİ |  |

![pytest](pytest.png)

## Ölçümler
| Uç | İstek | Ort. ms | p95 ms | En çok ms | Cevap KB |
|---|---|---|---|---|---|
| GET /api/durum | 200 | 0.90 | 1.77 | 4.5 | 0.5 |
| GET /api/olaylar?sonra=0 | 200 | 1.09 | 1.24 | 1.4 | 6.8 |
| GET /api/dersler | 200 | 0.99 | 1.15 | 1.8 | 0.2 |
| GET /api/ogrenciler?ders=BLM4021 | 200 | 1.04 | 1.19 | 1.3 | 3.7 |
| GET /api/tablo | 200 | 0.81 | 0.91 | 1.0 | 3.4 |
| GET /api/dosya (yoklama CSV) | 200 | 1.36 | 1.53 | 2.0 | 1.2 |
| POST /api/komut (hatalı komut) | 200 | 0.49 | 0.54 | 0.6 | 0.0 |

![uçlar](uc_olcumleri.png)

| Ölçüt | Sonuç | Ayrıntı | Durum (hedef ≤ 3 sn) |
|---|---|---|---|
| 2000 ardışık GET /api/durum | 0 hata | 1664 istek/sn | GEÇTİ |
| Okutma → sitede görünme (1 sn sorgulama, 20 ölçüm) | ort 809 ms | en çok 1296 ms | GEÇTİ |


![canlı](canli_akis_gecikmesi.png)

**Not:** Bu süreler Mac içidir (127.0.0.1). ESP32 + Wi-Fi'de cevaplar daha yavaş olacaktır (tipik 20–100 ms); hedef "okutmadan sonra sitede ≤ 3 sn" için 1 sn sorgulama yeterli pay bırakır. Adım 10'da gerçek cihazla ölçülecek.
