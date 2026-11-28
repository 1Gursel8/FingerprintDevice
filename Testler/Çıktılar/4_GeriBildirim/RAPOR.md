# Adım 4 — Sentetik verilerle sınama, ekran, LED ve buzzer

## Ne yapıldı
- `lib/cekirdek/desen.{h,cpp}`: LED ve buzzer zaman desenleri (`desenDurumu`), UTF-8 güvenli isim kısaltma.
- `src/donanim/oled_geri_bildirim.{h,cpp}`: SSD1306 OLED (U8g2, Türkçe `_te` font), RGB LED (LEDC PWM), buzzer; her loop() turunda desen pinlere uygulanır (bloklamaz, `delay()` yok).
- `src/donanim/saat_rtc.{h,cpp}`: DS3231 saat (yoksa yedek saat); `saat_ayarla` komutu.
- Butonlar: BTN1 cihaz bilgisi, BTN2 kayıtta öğrenciyi atla. `main.cpp` Adım 4 sürümü.
- Eşleşmede buzzer **sessiz** (yalnız yeşil LED), eşleşme yokken **kırmızı LED yanıp söner + buzzer öter** (KARARLAR R3).

## Geri bildirim kuralları
| Durum | Ekran | LED | Buzzer | Süre |
|---|---|---|---|---|
| Eşleşme var | Ad Soyad / Numara / EŞLEŞME VAR / saat | Yeşil, sabit | Sessiz | 2,5 sn |
| Eşleşme yok | EŞLEŞME YOK / Parmak izi / tanınmadı / saat | Kırmızı, 250 ms yanıp söner | Alarm: 200 ms öt / 200 ms sus | 2,5 sn |
| Görüntü alınamadı (3 deneme) | Görüntü alınamadı / tekrar okutun | Sarı, sabit | İki kısa bip | 1,5 sn |
| Bekleme | HAZIR / mod / Parmak okutun / saat | Sönük mavi | Sessiz | süresiz |


![ekranlar](ekranlar.png)

![desen](led_buzzer_cizelgesi.png)

## Birim testleri
**8/8 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_eslesme_yesil | GEÇTİ |  |
| test_eslesme_yok_kirmizi_alarm | GEÇTİ |  |
| test_bip_desenleri | GEÇTİ |  |
| test_kisalt | GEÇTİ |  |
| test_mesaj_sonra_bekleme | GEÇTİ |  |
| test_butonlar | GEÇTİ |  |
| test_saat_ayarla | GEÇTİ |  |
| test_gecersiz_saat_uyarisi | GEÇTİ |  |

![birim](birim_testleri.png)

## Sentetik verilerle sınama
30 kayıtlı (Kayıt Modu ile) + 10 kayıtsız öğrenci, her biri 10 kez, rastgele sırayla okutuldu (seviye başına 400 okutma). Gürültü: kötü görüntü (her deneme), FRR (kayıtlı parmağın bulunamaması), FAR (kayıtsız parmağın rastgele bir şablonla eşleşmesi).

| Gürültü | Kötü gör. / FRR / FAR | Okutma | Doğru kişi (kayıtlı) | Yanlış red | Yanlış kişi | Doğru red (kayıtsız) | Yanlış kabul | Okunamadı |
|---|---|---|---|---|---|---|---|---|
| Gürültüsüz | %0 / %0 / %0 | 400 | %100.0 | %0.0 | %0.0 | %100.0 | %0.0 | %0.0 |
| Düşük | %5 / %1 / %0.5 | 400 | %97.7 | %1.7 | %0.7 | %98.0 | %2.0 | %0.0 |
| Orta | %15 / %3 / %1 | 400 | %95.0 | %3.7 | %1.0 | %98.0 | %2.0 | %0.2 |
| Yüksek | %30 / %8 / %3 | 400 | %83.0 | %8.3 | %4.7 | %92.0 | %4.0 | %4.0 |

![özet](tanima_ozeti.png)

![sonuçlar](tanima_sonuclari.png)

**Yorum:** Gürültüsüzde sonuç %100 doğrudur. Gürültü arttıkça ölçülen yanlış red / yanlış kabul oranları ayarlanan sensör hata oranlarını izler: hatalar sistemden değil sensörden gelir. Gerçek AS608'in oranları Adım 10'da ölçülecek.

### Geri bildirim doğruluğu
Her okutmada ekran satırı, LED rengi, LED deseni ve buzzer deseni sonuca göre beklenenle karşılaştırıldı.

| Gürültü | Okutma | Geri bildirimi doğru | Oran | Durum |
|---|---|---|---|---|
| Gürültüsüz | 400 | 400 | %100.0 | GEÇTİ |
| Düşük | 400 | 400 | %100.0 | GEÇTİ |
| Orta | 400 | 400 | %100.0 | GEÇTİ |
| Yüksek | 400 | 400 | %100.0 | GEÇTİ |

![tutarlılık](geri_bildirim_dogrulugu.png)
