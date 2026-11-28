# Adım 5 — Ders Yoklama Modu

## Ne yapıldı
- `lib/cekirdek/ders_yoklama.{h,cpp}`: saf kural `yoklamaKurali()`, tablo, dosyalar. Site ders + **başlangıç saati** gönderir (`yoklama_baslat`), oturum o saate göre işler; 30. dakikada **kendiliğinden kapanır**.
- Dosyalar: `/<DERS>/yoklama_<YYYYMMDD_HHMM>.csv` (numara;ad;soyad;durum;saat;devamsizlik) **her okutmada** yeniden yazılır (önce dosya, sonra geri bildirim); kapanışta `/<DERS>/devamsizlik.csv` (dönem toplamı) güncellenir.
- `Cihaz`: DERS modu, `yoklama_baslat` / `oturum_bitir` komutları, bekleme ekranında canlı sayaç, `YOKLAMA` olayları (siteye canlı akış bunlardan olacak), `/oturum.json` ile **elektrik kesilse de oturum sürer**.
- Bulunan hata: yeniden başlatmada `devamEt()` tabloyu okumadan önce eziyordu — birim testi yakaladı, düzeltildi.

## Kurallar
| Okutma zamanı | Karar | Devamsızlık | Geri bildirim |
|---|---|---|---|
| başlangıçtan önce – 15:00 | GELDİ | 0 | Yeşil |
| 15:00 – 30:00 | GEÇ GELDİ | 0,5 | Sarı + iki kısa bip |
| 30:00 (otomatik kapanış) | okutmayanlar GELMEDİ | 1 | — |
| ikinci okutma | Zaten kayıtlı (değişmez) | — | Sarı |
| derse kayıtlı değil / eşleşme yok | kayıt yok | — | Kırmızı yanıp söner + alarm |

![ekranlar](ekranlar.png)

## Birim testleri
**10/10 test geçti**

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

![birim](birim_testleri.png)

## 5 haftalık simülasyon
BLM4021 (30 öğrenci); her oturumda geliş: %65 zamanında (−8..15 dk), %20 geç, %5 kapanıştan sonra, %10 gelmez; ayrıca 3 tekrar okutma, 2 başka ders öğrencisi, 1 kayıtsız parmak.

| Oturum | Dosya | Geldi (0) | Geç geldi (0,5) | Gelmedi (1) | Toplam devamsızlık |
|---|---|---|---|---|---|
| 1 | yoklama_20261201_1300.csv | 19 | 3 | 8 | 9.5 |
| 2 | yoklama_20261208_1300.csv | 20 | 5 | 5 | 7.5 |
| 3 | yoklama_20261215_1300.csv | 19 | 9 | 2 | 6.5 |
| 4 | yoklama_20261222_1300.csv | 20 | 6 | 4 | 7 |
| 5 | yoklama_20261229_1300.csv | 20 | 7 | 3 | 6.5 |


| Kontrol | Durum | Ayrıntı |
|---|---|---|
| K1 Her GELDİ/GEÇ kararı kurala uyuyor (okutma saniyesine göre) | GEÇTİ | 128 karar |
| K2 30. dakikadan sonra yoklama kaydı yok (oturum kapanmış) | GEÇTİ | kapanış 30:00–30:02 |
| K3 İkinci okutma → ZATEN_VAR (yeni kayıt yok) | GEÇTİ | 12 tekrar |
| K4 Başka dersin öğrencisi → DERSTE_YOK | GEÇTİ | 10 okutma |
| K5 Kayıtsız parmak → TANINMADI | GEÇTİ | 5 okutma |
| K6 Yoklama dosyaları: her öğrencinin durumu ve devamsızlığı beklenenle aynı | GEÇTİ | 5 dosya × 30 öğrenci, 0 hata |
| K7 Dosya adları ders koduyla ve başlangıç saatiyle | GEÇTİ | yoklama_20261201_1300.csv, yoklama_20261208_1300.csv … |
| K8 devamsizlik.csv toplamları = 5 oturumun toplamı | GEÇTİ | 30 öğrenci |

![kontroller](kontroller.png)

![çizelge](oturum1_zaman_cizelgesi.png)

![canlı](canli_tablo.png)

![devamsızlık](devamsizlik.png)

### Oturum 1 yoklama dosyası
![tablo](oturum1_tablosu.png)
