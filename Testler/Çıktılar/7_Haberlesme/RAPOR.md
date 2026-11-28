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
**6/6 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_durum | GEÇTİ |  |
| test_dersler_ogrenciler | GEÇTİ |  |
| test_yoklama_akisi | GEÇTİ |  |
| test_sinav_tablo | GEÇTİ |  |
| test_dosyalar | GEÇTİ |  |
| test_hatalar | GEÇTİ |  |

![birim](birim_testleri.png)

## Python ↔ sanal cihaz (gerçek HTTP)
**8/8 test geçti**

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

![pytest](pytest.png)

## Ölçümler
| Uç | İstek | Ort. ms | p95 ms | En çok ms | Cevap KB |
|---|---|---|---|---|---|
| GET /api/durum | 200 | 0.83 | 1.54 | 3.3 | 0.4 |
| GET /api/olaylar?sonra=0 | 200 | 0.65 | 0.71 | 0.8 | 2.4 |
| GET /api/dersler | 200 | 0.68 | 0.76 | 1.3 | 0.2 |
| GET /api/ogrenciler?ders=BLM4021 | 200 | 0.79 | 0.86 | 0.9 | 2.2 |
| GET /api/tablo | 200 | 0.76 | 0.85 | 1.0 | 3.1 |
| GET /api/dosya (yoklama CSV) | 200 | 1.31 | 1.50 | 4.4 | 1.1 |
| POST /api/komut (hatalı komut) | 200 | 0.49 | 0.54 | 0.6 | 0.0 |

![uçlar](uc_olcumleri.png)

| Ölçüt | Sonuç | Ayrıntı | Durum (hedef ≤ 3 sn) |
|---|---|---|---|
| 2000 ardışık GET /api/durum | 0 hata | 1588 istek/sn | GEÇTİ |
| Okutma → sitede görünme (1 sn sorgulama, 20 ölçüm) | ort 862 ms | en çok 1387 ms | GEÇTİ |


![canlı](canli_akis_gecikmesi.png)

**Not:** Bu süreler Mac içidir (127.0.0.1). ESP32 + Wi-Fi'de cevaplar daha yavaş olacaktır (tipik 20–100 ms); hedef "okutmadan sonra sitede ≤ 3 sn" için 1 sn sorgulama yeterli pay bırakır. Adım 10'da gerçek cihazla ölçülecek.
