# Adım 5 — Ders Yoklama Modu

## Ne yapıldı
- `lib/cekirdek/ders_yoklama.{h,cpp}`: saf kural `yoklamaKurali()`, tablo, dosyalar. Site ders + **başlangıç saati** gönderir (`yoklama_baslat`), oturum o saate göre işler; 30. dakikada giriş kapanır, çıkış okutması bitişten 15 dk önce açılır, oturum **bitişten 10 dk sonra** kapanır (V4). Ders en az 50 dk olacak şekilde başlatılır; `ders_erken_bitir` en erken 30. dakikada, çıkış 15 dk açık kalır (DonanımV1).
- Dosyalar: `/<DERS>/yoklama_<YYYYMMDD_HHMM>.csv` (numara;ad;soyad;durum;saat;devamsizlik;cikis_saati) **her okutmada** yeniden yazılır (önce dosya, sonra geri bildirim); kapanışta `/<DERS>/devamsizlik.csv` (dönem toplamı) güncellenir.
- `Cihaz`: DERS modu, `yoklama_baslat` / `oturum_bitir` komutları, bekleme ekranında canlı sayaç, `YOKLAMA` olayları (siteye canlı akış bunlardan olacak), `/oturum.json` ile **elektrik kesilse de oturum sürer**.
- Bulunan hata: yeniden başlatmada `devamEt()` tabloyu okumadan önce eziyordu — birim testi yakaladı, düzeltildi.

## Kurallar
| Okutma zamanı | Karar | Devamsızlık | Geri bildirim |
|---|---|---|---|
| başlangıçtan önce – 15:00 | GELDİ | 0 | Yeşil |
| 15:00 – 30:00 | GEÇ GELDİ | 0,5 | Sarı + iki kısa bip |
| 30:00 | giriş kapanır, okutmayanlar GELMEDİ (oturum açık kalır) | 1 | — |
| bitiş −15 dk … +10 dk | ÇIKIŞ ALINDI (okutmayana +0,5) | — | Yeşil |
| aynı sürede, girişi olmayan | YALNIZ ÇIKIŞ | 0,5 | Sarı + iki kısa bip |
| 30. dk'dan sonra ders erken bitirilirse | çıkış hemen açılır, 15 dk sonra oturum kapanır | — | Mavi + iki kısa bip |
| bitiş +10 dk | oturum kendiliğinden kapanır | — | Mavi + iki kısa bip |
| ikinci okutma | Zaten kayıtlı (değişmez) | — | Sarı |
| derse kayıtlı değil / eşleşme yok | kayıt yok | — | Kırmızı yanıp söner + alarm |

![ekranlar](ekranlar.png)

## Birim testleri
**22/22 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_kural_sinirlari | GEÇTİ |  |
| test_baslat_dosya | GEÇTİ |  |
| test_ders_senaryosu | GEÇTİ |  |
| test_geldi_ekran | GEÇTİ |  |
| test_devamsizlik_birikir | GEÇTİ |  |
| test_yeniden_baslatma | GEÇTİ |  |
| test_mod_kurallari | GEÇTİ |  |
| test_erken_okutma_siniri | GEÇTİ |  |
| test_ayni_yoklama_tekrar | GEÇTİ |  |
| test_baslatma_zaman_siniri | GEÇTİ |  |
| test_cikis_sinirlari | GEÇTİ |  |
| test_cikis_devamsizlik_tablosu | GEÇTİ |  |
| test_ders_suresi_siniri | GEÇTİ |  |
| test_erken_bitirme | GEÇTİ |  |
| test_erken_bitirme_30_45 | GEÇTİ |  |
| test_erken_bitirme_pencere_acikken | GEÇTİ |  |
| test_yalniz_cikis | GEÇTİ |  |
| test_yalniz_cikis_sinirlari | GEÇTİ |  |
| test_v4_dosya_uyumu | GEÇTİ |  |
| test_cikis_yeniden_baslatma | GEÇTİ |  |
| test_eski_dosya_uyumu | GEÇTİ |  |
| test_gece_yarisi_yeniden_baslatma | GEÇTİ |  |

![birim](birim_testleri.png)

## 5 haftalık simülasyon
BLM4021 (30 öğrenci); her oturumda geliş: %65 zamanında (−8..15 dk), %20 geç, %5 giriş kapandıktan sonra (30–40. dk; 35'ten sonrası yalnız çıkış sayılır), %10 gelmez; ayrıca 3 tekrar okutma, 2 başka ders öğrencisi, 1 kayıtsız parmak. Ders 50 dk; girenlerin %75'i çıkış okutur, %10'u çıkış açılmadan dener, %15'i okutmaz.

| Oturum | Dosya | Geldi | Geç geldi | Gelmedi (1) | Yalnız çıkış (0,5) | Çıkış okutan | Çıkış okutmayan (+0,5) | Toplam devamsızlık |
|---|---|---|---|---|---|---|---|---|
| 1 | yoklama_20261201_1300.csv | 19 | 3 | 8 | 0 | 12 | 10 | 14.5 |
| 2 | yoklama_20261208_1300.csv | 20 | 6 | 2 | 2 | 24 | 4 | 8 |
| 3 | yoklama_20261215_1300.csv | 21 | 5 | 4 | 0 | 22 | 4 | 8.5 |
| 4 | yoklama_20261222_1300.csv | 20 | 4 | 5 | 1 | 21 | 4 | 9.5 |
| 5 | yoklama_20261229_1300.csv | 20 | 8 | 1 | 1 | 25 | 4 | 7.5 |


| Kontrol | Durum | Ayrıntı |
|---|---|---|
| K1 Her GELDİ/GEÇ kararı kurala uyuyor (okutma saniyesine göre) | GEÇTİ | 126 karar |
| K2 30. dakikada giriş, 60. dakikada (bitiş 50 + 10) oturum kapanır; 30'dan sonra giriş yok | GEÇTİ | 4 geç deneme reddedildi |
| K3 İkinci okutma → ZATEN_VAR (yeni kayıt yok) | GEÇTİ | 13 tekrar + 11 erken çıkış denemesi |
| K4 Başka dersin öğrencisi → DERSTE_YOK | GEÇTİ | 10 okutma |
| K5 Kayıtsız parmak → TANINMADI | GEÇTİ | 5 okutma |
| K9 Çıkışlar yalnız bitiş −15 … +10 dk içinde (35:00–60:00) ve planlananların hepsi alındı | GEÇTİ | 100 çıkış |
| K10 Girişi olmayıp çıkış penceresinde (35:00–60:00) okutan → YALNIZ_CIKIS | GEÇTİ | 4 okutma |
| K6 Yoklama dosyaları: her öğrencinin durumu ve devamsızlığı beklenenle aynı | GEÇTİ | 5 dosya × 30 öğrenci, 0 hata |
| K7 Dosya adları ders koduyla ve başlangıç saatiyle | GEÇTİ | yoklama_20261201_1300.csv, yoklama_20261208_1300.csv … |
| K8 devamsizlik.csv toplamları = 5 oturumun toplamı | GEÇTİ | 30 öğrenci |

![kontroller](kontroller.png)

![çizelge](oturum1_zaman_cizelgesi.png)

![canlı](canli_tablo.png)

![devamsızlık](devamsizlik.png)

### Oturum 1 yoklama dosyası
![tablo](oturum1_tablosu.png)
