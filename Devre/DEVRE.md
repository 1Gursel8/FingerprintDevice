# Devre

Cihaz breadboard üzerinde kuruldu. ESP32 ve modüller masada durur, breadboard'a kablolarla bağlanır.

![Devre şeması](devre_semasi.png)

Şemadaki bütün **3V3** etiketleri birbirine, bütün GND sembolleri de birbirine bağlıdır. Şemayı
[devre_semasi_ciz.py](devre_semasi_ciz.py) çizer.

![Breadboard üzerindeki devre](devre_fotografi.jpg)

## Parçalar

| Parça | Görevi |
|---|---|
| ESP32 DevKit V1 (30 pin, ESP-WROOM-32, CP2102) | Ana kart |
| DY50 optik parmak izi sensörü (AS608 ailesi, 150 şablon) | Parmak izini okur, saklar ve karşılaştırır |
| 0,96" OLED (SSD1306, 128×64, I²C) | Öğrenciye ve hocaya mesaj gösterir |
| DS3231 saat modülü (pilli) | Tarih ve saati tutar |
| 5 mm RGB LED (ortak katot) | Renkli durum ışığı |
| Aktif buzzer modülü | Sesli uyarı |
| 1 × 1 kΩ, 3 × 100 Ω, 1 × 220 Ω direnç | Sensörün RX hattı (1 kΩ); LED'in renk bacakları (100 Ω) ve katodu (220 Ω) |
| Breadboard ve bağlantı kabloları | |

## 1. Bağlantılar

Pin numaraları kodda yalnız [config.h](../Kodlar/firmware/src/config.h) dosyasındadır.

| Modül | Modül pini | ESP32 | Not |
|---|---|---|---|
| DY50 | TX | D16 (RX2) | UART2, 57600 baud |
| DY50 | RX | D17 (TX2) | Arada 1 kΩ; TX ve RX ters takılırsa akımı sınırlar |
| DY50 | T-OUT | D27 | Bağlı, ama program kullanmıyor (`FP_TOUCH_VAR 0`) |
| DY50 | V+ ve T-3V3 | 3V3 | |
| OLED | SDA / SCL | D21 / D22 | I²C adresi 0x3C |
| DS3231 | SDA / SCL | D21 / D22 | OLED ile aynı hat; saat 0x68, modüldeki EEPROM 0x57 (kullanılmıyor) |
| RGB LED | Kırmızı | D25 | 100 Ω |
| RGB LED | Yeşil | D26 | 100 Ω |
| RGB LED | Mavi | D32 | 100 Ω |
| RGB LED | Katot (en uzun bacak) | GND | 220 Ω üzerinden |
| Buzzer | I/O | D13 | HIGH seviyesinde öter |
| OLED, DS3231, buzzer | VCC | 3V3 | |
| Bütün modüller | GND | GND | Ortak hat |

Devrede buton yok; D14 ve D33 boştur. Kod butonları destekler, ama bağlı olmadıklarında hiçbir etkileri olmaz.

## 2. Güvenlik

- Bütün modüller **3V3** hattından beslenir. ESP32 pinleri 5 V'a dayanıklı değildir. VIN pinine modül bağlanmaz.
- Kablolar yalnız USB çıkarılmışken takılıp çıkarılır.
- OLED'in pin sırası GND, VCC, SCL, SDA'dır. GND ile VCC ters takılırsa ekran bozulabilir.
- Sensörde kablo rengine değil, pinin üzerindeki yazıya bakılır.
- **DS3231 modülü 5 V'a bağlanmaz.** Bu tip modüllerde, pili şarj etmeye çalışan bir devre bulunur; CR2032 gibi şarj edilmeyen
  pillerde bu tehlikelidir. CR2032 takmadan önce şarj yolundaki direncin (üzerinde "201" yazan R4) sökülmesi önerilir.

## 3. Gerçek devrede yapılan testler

Ana programı denemeden önce her parçayı [examples](../Kodlar/firmware/examples) klasöründeki test programlarıyla tek tek
denedik. Ardından DonanımV1 sürümünü karta yükleyip sistemi siteyle birlikte uçtan uca çalıştırdık.

**Parça testleri**

| Parça | Test programı | Sonuç |
|---|---|---|
| ESP32 | `ornek_01_blink` | Program yüklendi ve çalıştı |
| I²C hattı | `ornek_02_i2c_tarama` | 3 adres bulundu: 0x3C, 0x57, 0x68 |
| OLED | `ornek_03_oled` | Türkçe harfler ve büyük koltuk yazısı doğru |
| RGB LED | `ornek_04_rgb_led` | Renkler doğru |
| Buzzer | `ornek_05_buzzer` | HIGH seviyesinde ötüyor, ses desenleri doğru |
| DS3231 | `ornek_07_rtc` | Saat ayarlandı ve ilerledi |
| DY50 | `ornek_08_as608` | Bağlantı kuruldu, kapasite 150; kayıt ve arama çalıştı |

**Uçtan uca denenen işlevler:** parmak kaydı, derse giriş ve çıkış okutması, dersi erken bitirme, yalnız çıkış okutma, sınav ve
koltuk atama, Excel işlemleri, elektrik kesintisinden sonra oturuma devam etme. Hepsi çalıştı. Devrede ısınma görülmedi.

Bu denemelerde çalışıp çalışmadığına baktık. Sensörün tanıma oranı, Wi-Fi gecikmesi ve uzun süreli çalışma için sayısal
ölçüm yapılmadı. [Testler/Çıktılar](../Testler/Çıktılar) klasöründeki sayılar, bilgisayarda çalışan sanal cihazdan alındı.

## 4. Karşılaşılan devre sorunları

| Sorun | Neden | Çözüm |
|---|---|---|
| I²C taramasında cihaz bulunamadı | SDA kablosu D21 yerine D19'daydı | Kablo D21'e alındı |
| LED'in mavisi yanmadı | D32 kablosu yanlış satırdaydı | Kablo dirençle aynı satıra alındı |
| Kart art arda yeniden başladı | Kabloda gevşek temas vardı | USB çıkarılıp kablolar kontrol edildi |
| Sensörün dokunma çıkışı beklenenin tersiydi | T-OUT, parmak varken 0 veriyor | Seviye ölçüldü; program parmağı görüntü sorgusuyla algılıyor |
| Karta yükleme başlamadı | Kart yükleme moduna kendiliğinden geçemiyor | Yükleme sırasında BOOT düğmesi basılı tutuldu |
