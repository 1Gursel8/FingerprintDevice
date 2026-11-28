# Adım 6b — Sınav Modu

## Ne yapıldı
- `lib/cekirdek/sinav.{h,cpp}`: giriş penceresi `sinavPenceresi()` (başlangıçtan **15 dk önce → 5 dk sonra**), sınav başında **plan** (Adım 6a, o dersin `sinav_gecmisi.csv`'si ile), okutma = yoklama + plandaki koltuk, +5 dk'da otomatik kapanış: gelmeyenler GELMEDİ, oturanların komşu çiftleri geçmişe eklenir.
- Her dersin **Ders Yoklama** ve **Sınav** modu ayrı dosyalarla: `/<DERS>/yoklama_*.csv`, `/<DERS>/sinav_*.csv`, `/<DERS>/sinav_*_plan.csv`, `/<DERS>/sinav_gecmisi.csv`.
- `Cihaz`: `sinav_baslat {ders, baslangic, satir, sutun}`, `oturum_bitir`; OLED'de koltuk **büyük punto**; `/oturum.json` ile yeniden başlatmada aynı plan ve girenler korunur.

![ekranlar](ekranlar.png)

## Birim testleri
**7/7 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_pencere | GEÇTİ |  |
| test_baslat | GEÇTİ |  |
| test_sinav_senaryosu | GEÇTİ |  |
| test_ardisik_sinavlar_cakismasiz | GEÇTİ |  |
| test_yeniden_baslatma | GEÇTİ |  |
| test_salon_dolu | GEÇTİ |  |
| test_uyari_ve_tekrar | GEÇTİ |  |

![birim](birim_testleri.png)

## Simülasyon: 4 ardışık sınav, 5×7 salon, 30 öğrenci
%85 pencere içinde gelir, %5 erken gelip reddedilir ve sonra tekrar gelir, %5 geç kalır, %5 gelmez; ayrıca 3 tekrar okutma, 1 başka ders öğrencisi, 1 kayıtsız parmak.

```
sinav 1: {"ok":true,"mesaj":"Sınav: BLM4021 2026-12-02 10:00, plan çakışması 0"} | girdi=26 gelmedi=4 plan_cakisma=0 plan_adim=0
sinav 2: {"ok":true,"mesaj":"Sınav: BLM4021 2026-12-16 10:00, plan çakışması 0"} | girdi=26 gelmedi=4 plan_cakisma=0 plan_adim=3
sinav 3: {"ok":true,"mesaj":"Sınav: BLM4021 2026-12-30 10:00, plan çakışması 0"} | girdi=27 gelmedi=3 plan_cakisma=0 plan_adim=2
sinav 4: {"ok":true,"mesaj":"Sınav: BLM4021 2027-01-13 10:00, plan çakışması 0"} | girdi=29 gelmedi=1 plan_cakisma=0 plan_adim=6
```

| Kontrol | Durum | Ayrıntı |
|---|---|---|
| S1 GİRDİ yalnız pencere içinde (−15:00 ≤ t < +5:00) | GEÇTİ | 108 giriş, en erken -877 sn, en geç 224 sn |
| S2 Açılmadan önce okutma → HENUZ_ACILMADI | GEÇTİ | 8 okutma |
| S3 +5 dk'da kapanış; geç gelen sınava alınmaz | GEÇTİ | 6 geç okutma reddedildi |
| S4 Tekrar okutmada aynı koltuk gösterilir | GEÇTİ | 9 tekrar |
| S5 Her girenin koltuğu = sınav başında hazırlanan plandaki koltuğu | GEÇTİ |  |
| S6 Aynı koltuğa iki öğrenci yok | GEÇTİ |  |
| S7 Gelmeyenin koltuğu tabloya yazılmaz | GEÇTİ |  |
| S8 Oturanlar arasında önceki sınav komşusu yok (her sınav, bağımsız hesap) | GEÇTİ | sınav 1: 0 / sınav 2: 0 / sınav 3: 0 / sınav 4: 0 |
| S9 sinav_gecmisi.csv = oturanların tüm komşu çiftleri | GEÇTİ | 141 çift |
| S10 Başka ders / kayıtsız parmak reddedildi | GEÇTİ |  |

![kontroller](kontroller.png)

| Sınav | Dosya | Giren | Komşu çifti | Önceki geçmiş çifti | Çakışma |
|---|---|---|---|---|---|
| 1 | sinav_20261202_1000.csv | 26 | 37 | 0 | 0 |
| 2 | sinav_20261216_1000.csv | 26 | 33 | 37 | 0 |
| 3 | sinav_20261230_1000.csv | 27 | 32 | 70 | 0 |
| 4 | sinav_20270113_1000.csv | 29 | 39 | 102 | 0 |


![düzenler](sinav_duzenleri.png)

![çizelge](sinav1_cizelgesi.png)

### Cihazdaki ders klasörü
```
ogrenciler.csv
sinav_20261202_1000.csv
sinav_20261202_1000_plan.csv
sinav_20261216_1000.csv
sinav_20261216_1000_plan.csv
sinav_20261230_1000.csv
sinav_20261230_1000_plan.csv
sinav_20270113_1000.csv
sinav_20270113_1000_plan.csv
sinav_gecmisi.csv
```
### `sinav_20261202_1000.csv` (ilk satırlar)
```
numara;ad;soyad;durum;koltuk;saat
99011001;Ahmet;Yılmaz;GIRDI;B5;09:50:49
99011002;Ayşe;Demir;GIRDI;B6;10:00:45
99011003;Mehmet;Kaya;GIRDI;E5;09:57:18
99011004;Zeynep;Şahin;GIRDI;A5;09:45:54
99011005;Mustafa;Çelik;GELMEDI;;
99011006;Elif;Yıldız;GIRDI;B7;09:53:16
99011007;Emre;Öztürk;GIRDI;B3;09:52:04
```
