# Adım 0 — İskelet ve geliştirme ortamı

## Ne yapıldı
- PlatformIO projesi (`Kodlar/firmware`): `esp32dev`, `esp32_sahte`, `native` (birim testleri), `sim` (sanal cihaz), 8 donanım modül test programı (`ornek_*`).
- `src/config.h`: pinler `DEVRE_YAPISI.md` §3 ile birebir.
- Çekirdek arayüzler: `ISensor` (AS608 komutları), `IGeriBildirim`, `IDepo`; yardımcılar: zaman, CSV, rastgele, RAM deposu.
- `SahteSensor`: AS608 gibi şablonları kendi içinde tutar; kötü görüntü / yanlış red / yanlış kabul oranları ayarlanabilir.

![mimari](mimari.png)

## Birim testleri
**7/7 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_zaman_donusum | GEÇTİ |  |
| test_zaman_tum_gunler | GEÇTİ |  |
| test_zaman_metin_cozme | GEÇTİ |  |
| test_csv | GEÇTİ |  |
| test_bellek_depo | GEÇTİ |  |
| test_rastgele | GEÇTİ |  |
| test_sahte_sensor_temel | GEÇTİ |  |

![birim](birim_testleri.png)

## Derlemeler
**11/11 ortam derlendi** (Arduino-ESP32 2.0.17, espressif32 6.x)

| Ortam | Derleme | RAM % | Flash % |
|---|---|---|---|
| esp32dev | GEÇTİ | 6.6 | 8.9 |
| esp32_sahte | GEÇTİ | 6.6 | 8.9 |
| sim | GEÇTİ | - | - |
| ornek_01_blink | GEÇTİ | 6.6 | 8.6 |
| ornek_02_i2c_tarama | GEÇTİ | 6.7 | 9.0 |
| ornek_03_oled | GEÇTİ | 7.0 | 9.6 |
| ornek_04_rgb_led | GEÇTİ | 6.6 | 8.7 |
| ornek_05_buzzer | GEÇTİ | 6.6 | 8.6 |
| ornek_06_butonlar | GEÇTİ | 6.6 | 8.6 |
| ornek_07_rtc | GEÇTİ | 6.7 | 10.1 |
| ornek_08_as608 | GEÇTİ | 6.6 | 8.7 |

![derleme](derlemeler.png)

## Sanal cihaz
```
Sanal cihaz iskeleti: sensor=ok kapasite=162 saat=2026-12-04 13:00:00
```
