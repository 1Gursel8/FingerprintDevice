# DonanımV1

Testler: C++ **94/94**, Python **55/55**. Simülasyon kontrolleri: **7/7**. Uçtan uca: **17/17**. Bu sayılar bilgisayardaki testlerdendir. Gerçek devre denemeleri: [Devre/DEVRE.md](../../../../Devre/DEVRE.md).

## Ne değişti
1. **Erken bitirme:** en erken 30. dakikada (eskiden 50). Çıkış hemen açılır ve **15 dk** açık kalır (eskiden 10).
2. **50 dk kuralı** yalnız dersi başlatırken geçerlidir. Siteden süre yerine **çıkış saati** girilir; aradaki süreyi hem site hem cihaz kontrol eder.
3. **Yalnız çıkış:** girişi olmayıp çıkış okutan 0,5 devamsızlık alır (eskiden okutması reddedilir, 1 alırdı).

## Devamsızlık
| Giriş | Çıkış okuttu | Çıkış okutmadı |
|---|---|---|
| Geldi | 0 | 0,5 |
| Geç geldi | 0,5 | 1 |
| Girişi yok | **0,5** (yeni) | 1 |

![zaman](zaman_semasi.png)

## Maddeler ve testleri
| Madde | Testler | Durum |
|---|---|---|
| Erken bitirme en erken 30. dk; çıkış 15 dk açık (30–45) | test_erken_bitirme_30_45, test_erken_bitirme, test_erken_bitirme_ve_sure_siniri, test_cikis_geri_sayimi_ve_erken_bitirme | GEÇTİ |
| Çıkış zaten açıkken erken bitirme: alınanlar kalır, yine 15 dk | test_erken_bitirme_pencere_acikken | GEÇTİ |
| Elektrik kesilse de 15 dk ve yalnız çıkış kaydı korunur | test_cikis_yeniden_baslatma | GEÇTİ |
| Ders en az 50 dk olacak şekilde başlatılır (cihaz + site) | test_ders_suresi_siniri, test_cikis_saati_kontrolu | GEÇTİ |
| Süre yerine çıkış saati girilir | test_cikis_saati_cihaza_gider, test_cikis_saati_onerisi | GEÇTİ |
| Yalnız çıkış okutan → 0,5 | test_yalniz_cikis, test_yalniz_cikis_sinirlari, test_kural_sinirlari, test_cikis_akisi_ve_devamsizlik | GEÇTİ |
| V3 ve V4 dosyaları yeni sürümde okunur | test_eski_dosya_uyumu, test_v4_dosya_uyumu | GEÇTİ |

![maddeler](maddeler.png)

## Rastgele simülasyon (40 ders, 30 öğrenci)
Ders süresi (50/60/90/110 dk), erken bitirme anı ve okutmalar rastgeledir. Beklenen sonuçlar Python'da bağımsız hesaplanır.

| Kontrol | Durum | Ayrıntı |
|---|---|---|
| S1 Erken bitirme yalnız 30. dk ile planlanan bitiş arasında kabul edildi | GEÇTİ | 27 kabul; 5 çok erken, 8 bitişten sonra ret |
| S2 Oturum erken bitirmede 15 dk, normal derste bitişten 10 dk sonra kapandı | GEÇTİ | 40 oturum, en çok 0 sn fark |
| S3 Her okutmanın kararı beklenenle aynı | GEÇTİ | 1872 okutma, 0 hata |
| S4 Yedi karar türünün hepsi denendi | GEÇTİ | en az görülen: ZATEN_CIKTI (96) |
| S5 Kapanıştaki durum ve devamsızlık beklenenle aynı | GEÇTİ | 1200 öğrenci-ders, 0 hata |
| S6 Yalnız çıkış okutan herkes 0,5 aldı; giriş saati yok | GEÇTİ | 104 kayıt |
| S7 devamsizlik.csv toplamları doğru; geldi + geç + gelmedi + yalnız çıkış = ders sayısı | GEÇTİ | 30 öğrenci |

![kontroller](simulasyon_kontrolleri.png)

![pencereler](simulasyon_pencereler.png)

## Uçtan uca deneme
| Adım | Durum | Ayrıntı |
|---|---|---|
| Formda süre kutusu yok, çıkış saati var; öneri 13:00–13:50 | GEÇTİ |  |
| 13:00–13:40 (40 dk): hata yazıyor, başlatma düğmesi pasif | GEÇTİ |  |
| Çıkış saati (12:30) başlangıçtan önce: hata yazıyor, düğme pasif | GEÇTİ |  |
| Siteyi atlayıp doğrudan gönderilen 40 dk'yı cihaz da reddediyor | GEÇTİ | Başlangıç ile çıkış saati arası 50–300 dk olmalı (girilen: 40 dk) |
| 13:00–13:50 (tam 50 dk) siteden başlatıldı | GEÇTİ | 13:00–13:50 |
| Girişler: 2 geldi, 2 geç geldi | GEÇTİ |  |
| 28. dakikada erken bitirme reddedildi | GEÇTİ | Ders, giriş kapanmadan (30. dk) bitirilemez; en erken 13:30'de bitirilebilir |
| 30. dk: girişi olmayanın okutması (çıkış kapalıyken) kabul edilmiyor | GEÇTİ | Mustafa Çelik / Giriş kapandı / Çıkış 13:35'de / 13:30 |
| Siteden 30. dakikada bitirildi: çıkış hemen açıldı, 15 dk açık | GEÇTİ | bitiş 13:30:08, çıkış 30–45. dk |
| Çıkış: 1 geldi ve 1 geç gelen okuttu | GEÇTİ |  |
| Girişi olmayan okuttu → yalnız çıkış; ikinci okutması sayılmadı | GEÇTİ |  |
| Elektrik kesintisi: oturum, 15 dk'lık süre ve yalnız çıkış kaydı korundu | GEÇTİ |  |
| Bitişten 13 dk sonra hâlâ açık (eski kural 10 dk idi) | GEÇTİ | 13:43:00 |
| 15 dk dolunca oturum kendiliğinden kapandı | GEÇTİ | 13:46:01 |
| Devamsızlıklar: 0 / 0,5 / 0,5 / 1 / 0,5 (yalnız çıkış) / 1 (hiç okutmadı) | GEÇTİ | [0, 0.5, 0.5, 1, 0.5, 1] |
| devamsizlik.csv'de yalniz_cikis sütunu var | GEÇTİ |  |
| Sitede hata kutusu yok | GEÇTİ |  |

![senaryo](senaryo.png)

## Cihaz ekranları (çizim)
![oled](oled_ekranlari.png)

## Site ekran görüntüleri
### Süre yerine çıkış saati
![](1_form_cikis_saati.png)
### 50 dk'dan kısa ders: düğme pasif
![](2_kisa_ders_ret.png)
### Çıkış saati başlangıçtan önce: düğme pasif
![](3_cikis_once_ret.png)
### 30. dk'dan önce: erken bitirme kapalı
![](4_30dk_oncesi.png)
### 30. dk'dan sonra: erken bitirme açık
![](5_30dk_sonrasi.png)
### Erken bitirildi: 15 dk çıkış; yalnız çıkış okutan öğrenci
![](6_cikis_acik.png)
### Kapanıştan sonra sonuç
![](7_sonuc.png)
