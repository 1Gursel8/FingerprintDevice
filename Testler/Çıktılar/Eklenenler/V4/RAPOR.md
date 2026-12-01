# Sürüm 4 (dal DonanımsızV4)

Testler: C++ **89/89**, Python **46/46**.

## Kural
| Giriş | Çıkış okuttu | Çıkış okutmadı |
|---|---|---|
| Geldi | 0 | 0,5 |
| Geç geldi | 0,5 | 1 |
| Gelmedi | — | 1 |

![zaman](zaman_semasi.png)

## Maddeler
| Madde | Testler | Durum |
|---|---|---|
| Çıkış penceresi (bitiş −15 … +10 dk) | test_cikis_sinirlari, test_ders_senaryosu, test_cikis_akisi_ve_devamsizlik | GEÇTİ |
| Devamsızlık: geldi 0/0,5 · geç 0,5/1 · gelmedi 1 | test_cikis_devamsizlik_tablosu, test_cikis_akisi_ve_devamsizlik | GEÇTİ |
| 30. dk'da yalnız giriş kapanır; oturum bitişten 10 dk sonra kapanır | test_ders_senaryosu, test_otomatik_kapanis_ve_devamsizlik | GEÇTİ |
| Ders süresi en az 50 dk | test_ders_suresi_siniri, test_yoklama_formu_sureyi_gonderir | GEÇTİ |
| Dersi erken bitirme (en erken 50. dk) | test_erken_bitirme, test_erken_bitirme_ve_sure_siniri, test_cikis_geri_sayimi_ve_erken_bitirme | GEÇTİ |
| Elektrik kesintisi, gece yarısı, eski sürüm dosyaları | test_cikis_yeniden_baslatma, test_gece_yarisi_yeniden_baslatma, test_eski_dosya_uyumu | GEÇTİ |
| Derste 'Oturumu bitir' onay ister | test_oturumu_bitir_derste_onay_ister | GEÇTİ |
| Excel içe aktarma (biçimler, bozuk dosya, Windows CSV) | test_excel_bicimleri, test_bozuk_dosya_ve_windows_csv, test_ornek_dosyalar | GEÇTİ |
| 10 + 5 kişilik liste: ortak öğrenciler tek parmak iziyle | test_once_10_kaydedilir_sonra_5_yuklenir, test_iki_liste_once_yuklenir_sonra_kaydedilir, test_5_kisilik_derste_yoklama | GEÇTİ |


## Uçtan uca deneme (sanal cihaz + gerçek site)
| Adım | Durum | Ayrıntı |
|---|---|---|
| 10 kişilik Excel siteden yüklendi | GEÇTİ |  |
| 10 öğrencinin parmağı kaydedildi | GEÇTİ | 20 okutma |
| 5 kişilik Excel yüklendi: 5'i de okutmasız tanınıyor | GEÇTİ | sensörde hâlâ 10 parmak izi |
| 90 dk'lık ders başlatıldı | GEÇTİ | Yoklama: BLM4021 2026-12-04 13:05, 90 dk (çıkış 14:20–14:45) |
| Girişler: 3 geldi, 2 geç | GEÇTİ |  |
| 30. dk'dan sonra oturum açık, gelen kabul edilmiyor | GEÇTİ |  |
| Çıkış açılmadan okutma çıkış sayılmıyor | GEÇTİ |  |
| 50. dk'dan önce erken bitirme reddedildi | GEÇTİ |  |
| Siteden erken bitirildi, çıkış hemen açıldı | GEÇTİ | 2026-12-04 14:00:05 |
| Çıkış okutmaları (2 geldi, 1 geç) | GEÇTİ |  |
| Bitişten 10 dk sonra oturum kendiliğinden kapandı | GEÇTİ |  |
| Devamsızlıklar: 0, 0, 0,5 (geldi/çıkışsız), 0,5, 1 (geç/çıkışsız), 1 (gelmedi) | GEÇTİ | {'01': 0, '02': 0, '03': 0.5, '04': 0.5, '05': 1, '06': 1, '07': 1, '08': 1, '09': 1, '10': 1} |
| Sitede hata kutusu yok | GEÇTİ |  |


## Ekran görüntüleri
### 10 kişilik Excel yüklendi
![](1_excel_10.png)
### 5 kişilik Excel yüklendi
![](2_excel_5.png)
### 5 öğrenci okutmasız tanınıyor
![](3_ortak_ogrenciler.png)
### Ders süresi girişi
![](4_yoklama_formu.png)
### Giriş kapandı; 50. dk'dan önce erken bitirme kapalı
![](5_ders_suruyor.png)
### Erken bitirildi, çıkış okutması açık
![](6_cikis_acik.png)
### Otomatik kapanıştan sonra sonuç
![](7_sonuc.png)
