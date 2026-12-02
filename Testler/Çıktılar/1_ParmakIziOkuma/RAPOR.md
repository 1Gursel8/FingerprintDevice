# Adım 1 — Parmak izi okuyucudan veri alma

## Ne yapıldı
- `lib/cekirdek/parmak_okuyucu.{h,cpp}`: bloklamayan durum makinesi. Her 100 ms'de sensöre bakar; parmak varsa GenImg → Img2Tz(tampon). Başarılıysa **HAZIR**; kötü görüntüde 3 kez dener, olmazsa **KOTU_GORUNTU** ("tekrar okutun"); parmak kalkana kadar aynı okutmayı ikinci kez işlemez (**KALKTI**).
- `src/donanim/as608_sensor.{h,cpp}`: gerçek AS608 sürücüsü (Adafruit Fingerprint; UART2 57600, TOUCH pini GPIO27).
- `src/main.cpp`: Adım 1 sürümü — okutma olaylarını ve süresini seri porta yazar. `esp32_sahte` ortamında seri porttan `parmak <n>` / `kaldir` ile sensörsüz denenebilir.
- `SahteSensor`'a komut süresi modeli eklendi (GenImg 200, Img2Tz 100, Search 150 ms — varsayım; gerçek sensörde ölçülmedi).

## Birim testleri
**8/8 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_parmak_yok | GEÇTİ |  |
| test_tek_okutma_tek_olay | GEÇTİ |  |
| test_tampon_secimi | GEÇTİ |  |
| test_yoklama_araligi | GEÇTİ |  |
| test_kotu_goruntu | GEÇTİ |  |
| test_bir_kotu_sonra_iyi | GEÇTİ |  |
| test_sensor_hatasi | GEÇTİ |  |
| test_ardisik_okutmalar | GEÇTİ |  |

![birim](birim_testleri.png)

## Sentetik okuma deneyi
Her senaryoda 500 okutma; parmak rastgele anda konur, 0,6–1,6 sn tutulur. "Kötü görüntü oranı": her görüntü denemesinin başarısız olma olasılığı (kuru/kirli/kısmi parmak).

| Kötü görüntü oranı | Okutma | Okundu | Tekrar okutun | Okunamadı | Ort. deneme | Ort. gecikme ms | p95 gecikme ms | Kalkış algılandı |
|---|---|---|---|---|---|---|---|---|
| %0 | 500 | %100.0 | %0.0 | %0.0 | 1.00 | 353 | 399 | %100 |
| %10 | 500 | %100.0 | %0.0 | %0.0 | 1.13 | 379 | 573 | %100 |
| %20 | 500 | %98.6 | %1.4 | %0.0 | 1.22 | 398 | 593 | %100 |
| %30 | 500 | %98.6 | %1.4 | %0.0 | 1.36 | 427 | 743 | %100 |
| %50 | 500 | %89.2 | %10.8 | %0.0 | 1.53 | 462 | 779 | %100 |

![özet](okuma_deneyi_ozet.png)

![sonuçlar](okuma_sonuclari.png)

![gecikme](okuma_gecikmesi.png)

**Yorum:** Kötü görüntü yokken okuma ≈0,35 sn sürer; 3 denemelik tekrar sayesinde %30 kötü görüntü oranında bile okutmaların çok büyük kısmı başarılıdır ve tüm gecikmeler 1,5 sn hedefinin altındadır. Her okutmada parmak kalkışı algılanır (aynı okutma iki kez işlenmez).

## Zaman çizelgesi
| t (ms) | Parmak | Olay |
|---|---|---|
| 300 | 1 | HAZIR |
| 1300 | 0 | KALKTI |
| 2200 | 1 | HAZIR |
| 3400 | 0 | KALKTI |
| 4400 | 1 | KOTU_GORUNTU |
| 5400 | 0 | KALKTI |

![çizelge](okuma_zaman_cizelgesi.png)
