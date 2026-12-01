> ⚠ DONANIM İÇİN GEÇERLİ (pinler, bağlantılar, güvenlik). Yazılım/iş kuralları için `Planlama/KARARLAR.md` esastır; bkz. `_GECERSIZ_OKU_BENI.md`.

# DEVRE YAPISI: Parmak İzi Yoklama Cihazı

> **Bu dosya devrenin TEK DOĞRU KAYNAĞIDIR.** `DEVRE.png` bu dosyanın çizimidir (`araclar/devre_ciz.py` ile üretilir). Kodda pinler yalnızca `firmware/src/config.h` içinde tanımlanır ve bu dosyadaki Bölüm 3 ile birebir aynı olmalıdır.
> **Değişiklik kuralı:** Pin veya bağlantı değişirse sıra şudur: önce bu dosya → sonra `config.h` → sonra `devre_ciz.py` ile `DEVRE.png` yeniden üretilir. Yapay zekâ pin değişikliğini **kullanıcıya sormadan yapmaz.**
>
> **Güncel devre (30.11.2026):** tek 830'luk breadboard; **butonlar kaldırıldı** (GPIO14, GPIO33 boş); yedek ESP32; sensör DY50,
> RX hattında 1 kΩ var. Satır satır yerleşim: `WindowsKurulum/WINDOWS_KURULUM.md` §3. §6.1'deki yerleşim ve buton satırları eski plandır.
>
> Kaynaklarla doğrulanamayan noktalar Bölüm 11'de listelidir; bunlar **Faz 1'de ölçülerek** kesinleşir.

---

## 0. Beş altın kural (parça yakmamak için)

1. **Bütün modüller 3V3'ten beslenir.** Breadboard'da **5 V rayı hiç kurulmaz.** ESP32'nin hiçbir pini 5 V toleranslı değildir (mutlak üst sınır ≈3,6 V).
2. **Kablo takıp çıkarırken USB çıkarılır.** Enerji varken bağlantı yapılmaz.
3. **AS608'in kablo renklerine güvenilmez.** Pinler modülün üzerindeki yazıdan veya ölçümden eşlenir.
4. **DS3231 kartına CR2032 takmadan önce şarj direnci sökülür** (Bölüm 4.3). Söküm yapılana kadar pil takılmaz.
5. **Modüller teker teker eklenir.** Her eklemeden önce USB çıkarılır, eklemeden sonra multimetreyle 3V3–GND arasında kısa devre olmadığı ölçülür (Bölüm 7).

---

## 1. Parçalar

Kullanılan parçalar:

| Parça | Görev | Ürün sayfası |
|---|---|---|
| ESP32-WROOM-32 DevKit V1, **30 pin** (×2, biri yedek) | Ana kart | https://www.robo90.com/esp-wroom-32-wifi-ve-bluetooth-gelistirme-karti-30-pin |
| **AS608** optik parmak izi sensörü (3,3 V, UART) | Parmak izi okuma ve eşleştirme | https://www.robo90.com/parmak-izi-okuyucu-sensor-modulu-as608 |
| 0,96" OLED SSD1306, I²C, 4 pin | Ekran | https://www.robotistan.com/096-inch-i2c-oled-ekran-ssd1306 |
| DS3231 RTC + AT24C32 (pil hariç) | Gerçek zamanlı saat | https://www.robotistan.com/ds3231-hassas-rtc-ve-24c32-hafiza-karti |
| CR2032 düğme pil | RTC yedek gücü | market / eczane |
| 5 mm RGB LED, **ortak katot** (×2) | Durum ışığı | https://www.robotistan.com/5mm-seffaf-rgb-ortak-katot |
| Aktif Buzzer Modülü, sürücülü, 3 pin | Ses | https://www.robotistan.com/ses-karti-buzzer-karti |
| 220 Ω 1 W, 100 Ω ¼ W, 1 kΩ ¼ W dirençler | LED ve buton dirençleri | Robotistan |
| 6×6 push buton (breadboard), 16 mm metal buton yeşil/kırmızı (kutu) | BTN1, BTN2 | Robotistan |
| 2N2222A, 1N4148 | **Yedek**, bu devrede kullanılmaz | Robotistan |

### Ek parçalar
| Parça | Neden |
|---|---|
| 470 µF / 16 V elektrolitik kondansatör (C1) | Wi-Fi akım sıçramalarında brownout (kartın kendiliğinden yeniden başlaması) riskini azaltır |
| 100 µF / 10–16 V elektrolitik (C2a) + 100 nF seramik (C2b) | AS608 beslemesini yerelde destekler |
| 47 Ω ¼ W direnç (×2, isteğe bağlı) | Yeşil/mavi LED 100 Ω ile soluk kalırsa |

> Buzzer modülü yerine muadil alınacaksa **"High level trigger"** yazan (HIGH ile öten) model tercih edilir. Hangi model gelirse gelsin VCC'si 3V3'e bağlanır (Bölüm 4.5).

---

## 2. Güç mimarisi

```
 USB (bilgisayar / 5 V 2 A adaptör)
   │ 5 V
   ▼
 ESP32 kartı: VIN/5V pini ──[C1 470 µF]── GND      ← VIN'e BAŞKA HİÇBİR ŞEY bağlanmaz
   │ kart üzerindeki 3,3 V regülatör (genelde AMS1117-3.3, ≈600–800 mA)
   ▼
 ESP32 3V3 pini ──► 3V3 rayı ──┬─ AS608 V+ ve Vt   ──[C2 100 µF + 100 nF]── GND
                               ├─ OLED VCC
                               ├─ DS3231 VCC
                               └─ Buzzer modülü VCC
 GND (ortak) ◄── tüm modüllerin GND'si, LED katodu, butonların diğer ucu
```

- **Tek güç girişi USB'dir.** USB takılıyken VIN'e veya 3V3'e başka bir kaynak bağlanmaz (geri besleme riski).
- **Güç bütçesi (3V3 hattı):**

| Tüketici | Tipik | Tepe |
|---|---|---|
| ESP32 (Wi-Fi gönderimi) | 80–150 mA | ≈240 mA + kısa sıçramalar |
| AS608 | ≈60 mA | ≈100–120 mA (tarama ışığı, doğrulanamadı) |
| OLED | ≈20 mA | ≈25 mA |
| DS3231 | <1 mA | birkaç mA (güç LED'i) |
| Buzzer (3V3) | 0 | ≈20–30 mA |
| RGB LED | <10 mA | <15 mA |
| **Toplam** | **≈200–300 mA** | **≈450–600 mA** |

  Regülatörün sınırının içinde ama payı az. Regülatör pratikte ısıyla sınırlanır: (≈4,7 − 3,3 V) × 0,5 A ≈ 0,7 W'ta belirgin ısınır. Sürekli yükün **≈400–500 mA'i aşmaması** hedeflenir; regülatör sıcaklığı T15 (2 saat) testinde elle kontrol edilir. **Kaliteli, kısa bir veri kablosu ve en az 1 A (önerilen 2 A) adaptör** kullanılır. Seri portta `Brownout detector was triggered` görülürse önce kablo/adaptör değiştirilir, sonra C1/C2 eklenir.

---

## 3. Pin tablosu (TEK DOĞRU KAYNAK)

| Modül | Modül pini | ESP32 pini | Ara eleman | Pin modu (kod) | Not |
|---|---|---|---|---|---|
| AS608 | V+ (Vi) | **3V3** | — | — | **5 V verilmez** |
| AS608 | Vt / 3V3T (dokunma beslemesi) | **3V3** | — | — | Bağlanmazsa TOUCH çalışmaz |
| AS608 | TX (sensörden çıkan veri) | **GPIO16** (RX2) | — | UART2 RX | Çapraz bağlantı: sensör TX → ESP RX |
| AS608 | RX (sensöre giren veri) | **GPIO17** (TX2) | — (isteğe bağlı seri 330 Ω–1 kΩ, §6.3; şemada yok) | UART2 TX | |
| AS608 | TOUCH / WAK | **GPIO27** | — | `INPUT_PULLDOWN` | Ölçüldü: aktif **LOW** (parmak varken 0). Ana program kullanmaz (`FP_TOUCH_VAR 0`) |
| AS608 | GND | GND | — | — | |
| AS608 | U+ / U− (varsa, USB hatları) | **boş** | — | — | Bağlanmaz |
| OLED | GND | GND | — | — | Bu kartta sıra **GND-VCC-SCL-SDA** |
| OLED | VCC | **3V3** | — | — | |
| OLED | SCL | **GPIO22** | — | I²C SCL | |
| OLED | SDA | **GPIO21** | — | I²C SDA | |
| DS3231 | VCC | **3V3** | — | — | **5 V verilmez** (pil şarjı + I²C 5 V riski) |
| DS3231 | GND | GND | — | — | |
| DS3231 | SCL | **GPIO22** | — | I²C SCL | OLED ile aynı hat |
| DS3231 | SDA | **GPIO21** | — | I²C SDA | OLED ile aynı hat |
| DS3231 | 32K, SQW, diğer taraftaki 4'lü header | **boş** | — | — | |
| RGB LED | R (kırmızı) | **GPIO25** | **220 Ω** | LEDC PWM | |
| RGB LED | G (yeşil) | **GPIO26** | **100 Ω** | LEDC PWM | Soluksa 47 Ω |
| RGB LED | B (mavi) | **GPIO32** | **100 Ω** | LEDC PWM | Soluksa 47 Ω |
| RGB LED | Ortak katot (en uzun bacak) | GND | — | — | |
| Buzzer modülü | VCC | **3V3** | — | — | **5 V değil** |
| Buzzer modülü | I/O (S) | **GPIO13** | — | `OUTPUT` | Aktif seviye Faz 1'de ölçülür |
| Buzzer modülü | GND | GND | — | — | |
| BTN1 (yeşil, cihaz bilgisi) | bir uç | **GPIO14** | **1 kΩ seri** | `INPUT_PULLUP` | Diğer uç GND; basınca LOW |
| BTN2 (kırmızı, iptal) | bir uç | **GPIO33** | **1 kΩ seri** | `INPUT_PULLUP` | Diğer uç GND; basınca LOW |
| C1 470 µF/16 V | + / − | VIN / GND | — | — | Kutuplu: çizgili bacak (−) GND'ye |
| C2 100 µF + 100 nF | + / − | 3V3 / GND | — | — | AS608 V+–GND'ye yakın |
| *(boş bırakılır)* | — | GPIO5 / 18 / 23 / 19 | — | — | İleride SD kart eklenirse diye boş tutulur (`EKLENECEK_SONRA.md`) |

**Kullanılmayan / yasak pinler:**
- **GPIO 0, 2, 12, 15** strapping pinleri: kullanılmaz (GPIO12 açılışta HIGH kalırsa kart açılmaz).
- **GPIO 5** de strapping pinidir; şimdi kullanılmaz (ileride SD kart eklenirse CS olarak kullanılabilir).
- **GPIO 6–11** dahili flash'a bağlıdır, header'da çoğu yoktur; kullanılmaz.
- **GPIO 34–39** yalnızca giriştir ve dahili pull-up/pull-down'ları yoktur.
- **GPIO 1, 3** (TX0/RX0) USB seri port içindir; kullanılmaz.
- **GPIO 16/17** WROOM-32'de serbesttir. **WROVER modülünde PSRAM'e gider** → kartın metal kapağında "ESP32-WROOM-32" yazdığı kontrol edilir.

### `config.h` için pin bloğu (birebir kullanılacak)
```cpp
// ---- Pinler: DEVRE_YAPISI.md Bölüm 3 ile birebir aynı olmalı ----
#define PIN_FP_RX        16   // ESP32 RX2  <- AS608 TX
#define PIN_FP_TX        17   // ESP32 TX2  -> AS608 RX
#define PIN_FP_TOUCH     27   // AS608 TOUCH/WAK (INPUT_PULLDOWN)
#define FP_BAUD          57600
#define FP_TOUCH_AKTIF_SEVIYE LOW // 30.11.2026 ölçümü: parmak varken 0
#define FP_TOUCH_VAR     0    // T-OUT kullanılmaz

#define PIN_I2C_SDA      21
#define PIN_I2C_SCL      22
#define OLED_ADRES       0x3C // I2C taramasında 0x3D çıkarsa değiştir
#define RTC_ADRES        0x68 // (kart üzerindeki EEPROM 0x57 — kullanılmıyor)

#define PIN_LED_R        25
#define PIN_LED_G        26
#define PIN_LED_B        32

#define PIN_BUZZER       13
#define BUZZER_AKTIF_SEVIYE HIGH // Robotistan modülü HIGH ile öter; muadilde ölçülerek değiştir

#define PIN_BTN1         14   // INPUT_PULLUP, basınca LOW
#define PIN_BTN2         33   // INPUT_PULLUP, basınca LOW

// GPIO 5, 18, 19, 23 boş bırakılır (ileride SD kart için)
```

---

## 4. Modül ayrıntıları

### 4.1 ESP32 DevKit V1 (30 pin)
- Fiziksel pin sırası (USB aşağıda, anten yukarıda, üstten bakınca):
  - **Sol sıra (EN tarafı), yukarıdan aşağı:** EN, VP(36), VN(39), D34, D35, **D32, D33, D25, D26, D27, D14**, D12, **D13, GND, VIN**
  - **Sağ sıra, yukarıdan aşağı:** D23, **D22**, TX0, RX0, **D21**, D19, D18, D5, **TX2(17), RX2(16)**, D4, D2, D15, **GND, 3V3**
  - Klon kartlarda sıra farklı olabilir: **kartın üzerindeki yazı esastır.**
- USB-seri çipi ürün sayfasında yazmıyor (doğrulanamadı). Kart gelince USB yanındaki çipin yazısına bakılır: **CP2102** → Silicon Labs CP210x sürücüsü; **CH340/CH9102** → WCH sürücüsü. Windows'ta Aygıt Yöneticisi'nde `COMx` görünmelidir.
- 3V3 pini kartın regülatöründen çıkar; buradan modüller beslenir. Regülatörün yazısı (ör. AMS1117-3.3) kart gelince not edilir.

### 4.2 AS608 parmak izi sensörü
- **Besleme yalnızca 3,3 V.** Kaynaklar 5 V toleransı konusunda çelişiyor; satıcı sayfası 3,3 V diyor → 5 V **kesinlikle verilmez**.
- Yaygın 6 pinli AS608 (ATK tipi) pinleri: **Vi (V+), TX, RX, GND, WAK (TOUCH), Vt (3V3T)**. Bazı kartlarda ayrıca **U+ / U−** (USB) vardır, bağlanmaz.
- **Konnektör ve kablo:** Genelde 1,25 mm aralıklı 6 pin; kablo renkleri üreticiye göre **değişir** (bir kaynakta kırmızı=V+, siyah=GND, sarı=TX, beyaz=RX, mavi=TOUCH, yeşil=3V3T; başka kaynaklarda farklı). **Renge göre bağlanmaz.**
- **UART:** 3,3 V TTL; ESP32 ile doğrudan uyumlu, seviye dönüştürücü gerekmez. Varsayılan hız **57600 baud** (Adafruit kütüphanesi örnekleri). Faz 1'de `verifyPassword()` ile doğrulanır.
- **TOUCH / WAK:** Parmak değdiğinde sinyal verir. Çalışması için **Vt pininin 3V3'e bağlı olması gerekir.** Kaynakların çoğunluğu **aktif HIGH** diyor (bir kaynak aktif LOW). Bu yüzden GPIO27 `INPUT_PULLDOWN` yapılır (pull-up kullanılırsa pin hep HIGH okunup "parmak var" sanılabilir). Seviye Faz 1'de ölçülür.
- Bazı optik AS608/FPM10A klonlarında yalnızca 4 pin (V+, TX, RX, GND) vardır. **TOUCH pini yoksa** GPIO27 boş kalır ve firmware 100 ms aralıkla `getImage()` sorgular (polling); bu da hız hedefine yeter.
- Şablon kapasitesi modele göre değişir (162/300), `getParameters()` ile okunur.

### 4.3 DS3231 RTC modülü
- Adresler: **DS3231 = 0x68**, karttaki AT24C32 EEPROM = **0x57**. OLED (0x3C) ile çakışma yok.
- Kartta SDA/SCL için ≈4,7 kΩ pull-up dirençleri vardır; ek pull-up gerekmez.
- ⛔ **Pil şarj devresi:** Kart, VCC'den ≈200 Ω direnç + diyot üzerinden pili **şarj etmeye çalışır** (satıcı sayfası da bunu yazar ve CR2032 için söküm ister). CR2032 şarj edilemez:
  - 5 V beslemede pile ≈4,3 V gider → **pil şişebilir, akabilir, ısınabilir.**
  - 3,3 V beslemede pile ≈2,7 V gider → pil zaten daha yüksek gerilimde olduğu için akım pratikte akmaz, risk düşük.
  - **Yapılacak:** Kart yalnızca 3V3'ten beslenir **ve** CR2032 takılmadan önce şarj yolundaki ≈200 Ω SMD direnç (genelde "201" kodlu) veya diyot sökülür ya da yolu kesilir. Sonra **pil çıkarılmış ve kart enerjisizken** multimetre diyot/süreklilik kademesinde **iki yönde** ölçülür (kırmızı uç VCC'de–siyah uç pil (+) yuvasında, sonra ters): iki yönde de **OL / açık devre** görülmelidir (yol yalnız diyotla kalsaydı bir yönde iletim görülürdü; tek yön ölçümü yanıltır). Söküm havya ile yapılırken pil takılı olmaz.
  - Söküm yapılana kadar **pil takılmaz**; RTC USB'den beslenir, saat panelden "Saati eşitle" ile ayarlanır.

### 4.4 OLED (SSD1306, 128×64, I²C)
- Bu ürünün pin sırası **GND – VCC – SCL – SDA** (GND önce). **GND ve VCC ters bağlanırsa OLED yanar.** Kartın üzerindeki yazı her zaman kontrol edilir.
- 3–5 V ile çalışır ama **3V3'e bağlanır**: 5 V verilirse karttaki pull-up'lar SDA/SCL'yi 5 V'a çeker ve ESP32 pinleri zarar görür.
- Adres genelde **0x3C**; I²C taramasında 0x3D çıkarsa `config.h`'de değiştirilir.
- Ekran sürücüsü **U8g2** ile kullanılır: Türkçe harfleri kapsayan `_te` sonekli fontlarla `ş ğ ı İ` doğrudan görünür. Faz 1'de test ekranıyla doğrulanır; eksik glif çıkarsa yedek olarak `ş→s, ğ→g, ı→i, İ→I, ö→o, ü→u, ç→c` dönüşümü kullanılır.

### 4.5 Aktif buzzer modülü (sürücülü)
- Robotistan sayfası: **3,3–5 V**, **HIGH ile öter, LOW ile susar**, fotoğrafta "High Level" yazılı NPN sürücülü kart. Pin sırası kartın yazısından okunur (genelde VCC – I/O – GND veya GND – I/O – VCC).
- **VCC → 3V3.** Gerekçe: Muadil olarak gelen PNP sürücülü (LOW ile öten) bir kart 5 V'tan beslenirse 3,3 V'luk HIGH sinyali transistörü kapatamaz, buzzer hiç susmaz ve GPIO'ya akım sızar. 3V3 besleme her iki tipte de güvenlidir.
- **Ses yeterli mi?** Modüldeki eleman büyük olasılıkla 5 V'luk aktif buzzerdır; 3V3'te ses kısılır, nadiren hiç ötmeyebilir. Faz 1'de denenir (Bölüm 8).
- **Ses yetersizse:** buzzer 5 V'a **bağlanmaz**. Önce kullanıcıya sorulur; çözüm olarak ayrık bir 3V3 aktif buzzer ya da yedek parçalarla (2N2222A + 1N4148) sürücü devresi kurulabilir.
- **Bağlamadan önce test:** Modül 3V3 ile beslenip I/O boşta bırakılır, I/O gerilimi ölçülür: ≈0 V → HIGH ile öten (NPN); ≈3,3 V → LOW ile öten (PNP). Sonuç `BUZZER_AKTIF_SEVIYE`'ye yazılır.
- Firmware açılışta pini **hemen sessiz seviyeye** çeker. Açılışta kısa bir cıvıltı zararsızdır.
- Modülün kendi sürücüsü olduğu için **2N2222A ve 1N4148 kullanılmaz** (yedek).

### 4.6 RGB LED (ortak katot)
- **En uzun bacak ortak katottur → GND.** Diğer bacaklar: kırmızı, yeşil, mavi (sıra için LED'i ışığa tutup bacaklara bak veya 3V3 + 220 Ω ile tek tek dene).
- Akımlar (3,3 V çıkışta): kırmızı 220 Ω ile ≈5–6 mA; yeşil/mavi 100 Ω ile ≈1–4 mA. Hepsi ESP32 pin sınırının (≈20 mA önerilen, 40 mA mutlak) çok altında.
- Yeşil/mavinin ileri gerilimi (≈3,0–3,2 V) 3,3 V'a çok yakın olduğu için soluk yanabilir. Gerekirse 47 Ω kullanılır (en fazla ≈13 mA, güvenli). **LED asla dirençsiz bağlanmaz.**
- 1 W 220 Ω direncin bacakları kalındır ve breadboard yaylarını gevşetebilir. Breadboard'da iki adet 100 Ω seri bağlanarak (200 Ω) da kullanılabilir; 1 W direnç pertinaksta kullanılır.
- **Tipik bacak sırası** (5 mm ortak katot, düz kenar solda): **R – K (en uzun) – G – B**. Üreticiye göre değişebilir; 3V3 + 220 Ω ile tek tek denenerek doğrulanır.
- PWM: LEDC, 5 kHz, 8 bit. Proje **Arduino-ESP32 2.0.17** kullanır: `ledcSetup(kanal, 5000, 8); ledcAttachPin(pin, kanal); ledcWrite(kanal, değer);` (3.x'teki `ledcAttach` kullanılmaz).

### 4.7 Butonlar
- `INPUT_PULLUP`: basılı değilken HIGH, basınca LOW. Buton bir ucu GPIO'ya (1 kΩ seri direnç üzerinden), diğer ucu GND'ye.
- **Seri 1 kΩ neden?** Yazılım hatasıyla pin yanlışlıkla `OUTPUT HIGH` yapılırsa, butona basınca pin doğrudan GND'ye kısa devre olmaz; ayrıca dokunmayla gelen statik elektriğe (ESD) karşı korur. LOW seviyesi ≈0,07 V olur, sorunsuz okunur.
- **6×6 butonlar:** 4 bacağın ikişer ikisi kendi içinde (sürekli) bağlıdır. Buton breadboard'un orta oluğunu aşacak şekilde takılır ve **çapraz karşı köşedeki iki bacak** kullanılır; bu çift her zaman anahtar gibi çalışır. Yanlış çift seçilirse buton sürekli basılı okunur (zarar vermez). Emin olmak için multimetreyle basmadan (açık) ve basarak (kısa) ölçülür.
- **16 mm metal butonlar** (kutu): 2 terminal, normalde açık, LED'siz (gelince terminal sayısı kontrol edilir). Lehim tırnaklarına makaron geçirilir; gövde ile terminaller arasında süreklilik olmadığı ölçülür.
- Debounce yazılımla yapılır (≈30–50 ms). BTN1 = cihaz bilgisini göster, BTN2 = öğrenci kaydını iptal et.
- GPIO14 açılışta kısa süre sinyal (PWM) verir; bu sırada butona basılıysa seri 1 kΩ akımı ≈3 mA ile sınırlar.

### 4.8 Kondansatörler
- **C1 470 µF/16 V elektrolitik:** + bacak (uzun, çizgisiz) **VIN**'e, − bacak (çizgili, kısa) **GND**'ye.
- **C2a 100 µF elektrolitik + C2b 100 nF seramik** (iki ayrı parça, **paralel**): AS608'in 3V3 ve GND uçlarına yakın, ikisi de 3V3–GND arasına. C2a kutupludur (çizgili bacak GND), C2b'nin kutbu yoktur.
- **C2 ne işe yarar?** Bir "dekuplaj/yerel depo" kondansatörüdür. Devrenin hiçbir sinyaline bağlanmaz; yalnızca **3V3 hattı ile GND arasına** konur (iki bacağı: biri 3V3'e, biri GND'ye). AS608 parmak okurken ışığını yakınca kısa süreli akım çeker; Wi-Fi da aynı anda akım sıçraması yapabilir. Uzun breadboard kabloları bu ani akımı hemen getiremez ve 3V3 kısa süre çöker (sensörde iletişim hatası, ESP32'de brownout). C2 sensörün hemen yanında küçük bir enerji deposu gibi bu açığı kapatır: 100 µF büyük ve yavaş dalgalanmaları, 100 nF hızlı/yüksek frekanslı gürültüyü yutar. Bu yüzden **sensör konnektörüne yakın** takılır. Şemada AS608'in Vt (3V3) hattına bağlı gösterilmiştir; V+ ve Vt aynı 3V3 hattı olduğundan ikisinin yanına da takılabilir.
- **C1 aynı mantıkla** ESP32'nin girişinde (VIN–GND) USB'den gelen 5 V'u destekler.
- ⛔ **Elektrolitik ters takılırsa ısınır ve patlayabilir.** Gerilimi 16 V (veya en az 10 V) olmalıdır.
- Breadboard'ın ilk günlerinde kondansatörsüz başlanabilir; brownout görülürse veya Wi-Fi eklenince (Faz 4) takılır. Lehimli kartta (Faz 6) mutlaka bulunur.
- 470 µF, USB'nin önerdiği değerden büyüktür; takma anında bilgisayar portu çok kısa kesilebilir (zararsız). Bilgisayar kartı tanımazsa USB çıkarılıp yeniden takılır; sorun sürerse C1 yerine 220 µF kullanılır.


### 4.9 Net listesi (her ağ ve üyeleri)
```
NET_3V3   : ESP32.3V3, AS608.Vi, AS608.Vt, OLED.VCC, DS3231.VCC, BUZ.VCC, C2a(+), C2b
NET_GND   : ESP32.GND (iki pin), AS608.GND, OLED.GND, DS3231.GND, BUZ.GND, RGB.K,
            BTN1.b, BTN2.b, C1(−), C2a(−), C2b
NET_VIN   : ESP32.VIN, C1(+)                      (başka hiçbir şey)
NET_SDA   : ESP32.GPIO21, OLED.SDA, DS3231.SDA
NET_SCL   : ESP32.GPIO22, OLED.SCL, DS3231.SCL
NET_FP_RX : ESP32.GPIO16, AS608.TX
NET_FP_TX : ESP32.GPIO17, AS608.RX
NET_TOUCH : ESP32.GPIO27, AS608.WAK/TOUCH
NET_LED_R : ESP32.GPIO25 — R1 220 Ω — RGB.R
NET_LED_G : ESP32.GPIO26 — R2 100 Ω — RGB.G
NET_LED_B : ESP32.GPIO32 — R3 100 Ω — RGB.B
NET_BUZ   : ESP32.GPIO13, BUZ.I/O
NET_BTN1  : ESP32.GPIO14 — R4 1 kΩ — BTN1.a
NET_BTN2  : ESP32.GPIO33 — R5 1 kΩ — BTN2.a
BOŞ       : AS608.U+/U−, DS3231.32K/SQW/ikinci header, ESP32 diğer pinler
```

### 4.10 Yazılım tarafı için donanım parametreleri
| Konu | Değer |
|---|---|
| AS608 UART | `Serial2.begin(57600, SERIAL_8N1, 16, 17)` → `Adafruit_Fingerprint finger(&Serial2)` |
| AS608 varsayılan şifre / adres | `0x00000000` / `0xFFFFFFFF` (Adafruit kütüphanesi varsayılanı) |
| I²C | `Wire.begin(21, 22); Wire.setClock(400000);` (sorun çıkarsa 100 kHz) |
| OLED | 128×64, reset pini yok, U8g2: `U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE); oled.setI2CAddress(0x3C*2); oled.begin(); oled.enableUTF8Print();` (U8g2 adresi 8 bit ister: 0x78) |
| DS3231 | RTClib `RTC_DS3231`; ZS-042 tipi kartta 6'lı header sırası genelde 32K–SQW–SCL–SDA–VCC–GND (kart yazısı esas) |
| TOUCH | `pinMode(27, INPUT_PULLDOWN)`; kesme (interrupt) veya sorgulama |
| Butonlar | `pinMode(14/33, INPUT_PULLUP)`; basılı = LOW |
| Buzzer | `pinMode(13, OUTPUT); digitalWrite(13, !BUZZER_AKTIF_SEVIYE)` — **setup()'ın ilk satırlarında** |
| RGB | LEDC kanal 0/1/2, 5 kHz, 8 bit (`ledcSetup`/`ledcAttachPin`, Arduino 2.0.17); ortak katot → değer büyüdükçe parlaklık artar |

---

## 5. I²C hattı
- Tek hat, iki cihaz: **SDA = GPIO21, SCL = GPIO22.** Kod: `Wire.begin(21, 22);`
- Beklenen tarama sonucu: **0x3C** (OLED), **0x57** (EEPROM), **0x68** (RTC).
- Pull-up'lar modüllerin üzerindedir (paralel ≈2–3 kΩ, 3,3 V için uygun). Ek direnç takılmaz.
- Kablolar kısa tutulur (breadboard'da < 20 cm).

---

## 6. Breadboard kurulumu (Faz 1–5)

### 6.1 Yerleşim
```
   Breadboard A (sol)                 Breadboard B (sağ)
 ┌─────────────────────────┐       ┌─────────────────────────┐
 │ + 3V3  ──────────────── │       │ ──────────────── + 3V3  │  ← üst çift: 3V3 + GND
 │ − GND  ──────────────── │       │ ──────────────── − GND  │
 │                         │ESP32  │                         │
 │  RGB LED + dirençler    │sol│sağ│   OLED     DS3231       │
 │  Butonlar + 1 kΩ        │sıra sıra   AS608 (+C2a, C2b)    │
 │  Buzzer modülü          │       │                         │
 │ − GND  ──────────────── │       │ ──────────────── − GND  │  ← alt çift: yalnız GND
 │ + (KULLANMA) ────────── │       │ ────────── (KULLANMA) + │  ← boş + rayı: bantla kapat
 └─────────────────────────┘       └─────────────────────────┘
```
- 30 pinli ESP32 tek bir 830'luk breadboard'a takılınca bir tarafta neredeyse hiç boş delik kalmaz. Bu yüzden **iki breadboard yan yana** konur ve ESP32 aralarına oturtulur: sol pin sırası A'nın kenar sütununda, sağ pin sırası B'nin kenar sütununda (gerekirse aradaki güç rayı sökülür). Kart genişliği gelince ölçülür. **ESP32 pinleri asla güç rayı deliklerine takılmaz** (takılırsa pinler birbirine kısa devre olur; §6.2 adım 2'deki ölçüm bunu yakalar).
- **Raylar:** Yalnızca **3V3 (kırmızı)** ve **GND (mavi/siyah)**. 5 V rayı **kurulmaz**. İki breadboard'ın GND rayları ve 3V3 rayları birbirine bağlanır. Rayları kırmızı/siyah bantla işaretle.
- Bazı 830'luk breadboard'larda kenar rayları **ortadan bölünmüştür** (çizgide boşluk). Multimetreyle süreklilik ölçülür, bölünmüşse köprü kablo takılır.
- Kablo renkleri: kırmızı = 3V3, siyah = GND, yeşil = UART, mavi = I²C, mor/diğer = sinyal (görseldeki renklerle aynı).
- Breadboard'un altına/üstüne metal parça (kesik tel ucu) düşmemesine dikkat edilir.

### 6.2 Kurulum sırası (her adımda: USB çıkar → bağla → ölç → USB tak → test)
1. **Yalnız ESP32:** Breadboard'a takmadan USB'ye bağla, blink yükle. 3V3 pini ≈3,3 V (3,2–3,4), VIN ≈4,5–5,0 V olmalı. Regülatör elle ısınmamalı.
2. **Raylar:** ESP32'yi tak, 3V3 → 3V3 rayı, GND → GND rayı. USB takmadan önce 3V3–GND ve VIN–GND arası ölçülür: kısa devre (≈0 Ω) olmamalı.
3. **OLED:** pin sırasını kartın yazısından oku (GND-VCC-SCL-SDA). I²C tarayıcıyı çalıştır → 0x3C.
4. **DS3231** (söküm yapılmışsa pil takılı): tarayıcı → 0x68 ve 0x57. Saat okuma/ayarlama testi.
5. **RGB LED + 3 direnç:** renk testi (kırmızı, yeşil, mavi, sarı = R+G, beyaz).
6. **Butonlar + 1 kΩ:** seri porta basıldı/bırakıldı yazdır, debounce testi.
7. **Buzzer modülü:** önce VCC=3V3, GND bağlıyken I/O'yu boşta ölç (Bölüm 4.5); sonra GPIO13'e bağla, HIGH/LOW testi.
8. **En son AS608** (Bölüm 6.3).

### 6.3 AS608'i ilk kez bağlama
1. Modülün üzerindeki pin yazılarını oku; fotoğrafını çek (`docs/fotograflar/`). Kablo renk → pin eşlemesini kâğıda yaz.
2. Önce **yalnız V+ ve GND**'yi bağla, USB tak: V+ ile GND arası **3,3 V** ölçülmeli. Sensör kısa süre ışık yakabilir.
3. USB çıkar, **Vt**'yi 3V3'e bağla. USB tak: TX hattı boştayken ≈3,3 V olmalı (UART boşta HIGH). TOUCH çıkışını parmaklı ve parmaksız ölç; **3,3 V'u geçmemeli.**
4. USB çıkar, TX → GPIO16, RX → GPIO17, TOUCH → GPIO27 bağla.
5. Test programı: `verifyPassword()` başarılı mı (başarısızsa önce TX ve RX kablolarının yerini değiştir — en sık hata budur; ters takılınca iki çıkış birbirine bağlanır; ikisi de 3,3 V olduğundan kısa süre genelde zarar vermez, yine de güvence için GPIO17 → sensör RX hattına seri 330 Ω–1 kΩ **önerilir**), `getParameters()` ile kapasite, 1 parmak kaydet/ara, TOUCH seviyesini seri porta yazdır.
6. Her adımda ilk 10 saniye parmakla ısınma kontrolü (regülatör, sensör). Koku veya sıcaklık varsa **hemen USB çıkar.**

---

## 7. İlk enerji verme kontrol listesi (her yeni bağlantıdan sonra)
- [ ] USB çıkarıldı, bağlantı yapıldı.
- [ ] Multimetre (direnç/süreklilik): **3V3–GND**, **VIN–GND** ve **VIN–3V3** arası kısa devre yok. Not: C1/C2 takılıyken ölçü aleti önce düşük bir değer gösterip sonra **yükselir** (kondansatör dolar) — bu normaldir; **0 Ω civarında sabit kalıyorsa kısa devre** vardır.
- [ ] Hiçbir modül pini VIN'e gitmiyor; 5 V rayı yok.
- [ ] Kutuplu parçalar (elektrolitik, LED katodu) doğru yönde.
- [ ] USB takıldı; 10 sn içinde ısınan parça yok, ESP32'nin güç LED'i yanıyor.
- [ ] Seri monitörde reset döngüsü veya `Brownout` yok.

---

## 8. Faz 1'de ölçülüp buraya yazılacaklar
| Ölçüm | Beklenen | Ölçülen | Tarih |
|---|---|---|---|
| ESP32 modülü WROOM-32 mi? | WROOM-32 | | |
| USB-seri çipi | CP2102 / CH340 / CH9102 | CP2102 (kart: ESP32-D0WD-V3 rev 3.1) | 30.11.2026 |
| Regülatör yazısı | AMS1117-3.3 vb. | | |
| AS608 pin sırası ve kablo renkleri | — | | |
| AS608 `verifyPassword()` @57600 | başarılı | başarılı (DY50) | 30.11.2026 |
| AS608 şablon kapasitesi | 162 / 300 | 150 | 30.11.2026 |
| AS608 TOUCH seviyesi (parmak var / yok) | HIGH / LOW | **LOW / HIGH** (aktif LOW) | 30.11.2026 |
| Buzzer I/O boşta gerilimi → aktif seviye | ≈0 V → HIGH ile öter | HIGH ile öter | 30.11.2026 |
| I²C tarama | 0x3C, 0x57, 0x68 | 0x3C, 0x57, 0x68 | 30.11.2026 |
| DS3231 şarj direnci söküldü mü; pil çıkarılmışken pil(+)–VCC iki yönde de açık devre mi? | evet | **Hayır, R4 sökülmedi; pil takılı değil, TAKILMAZ** | 30.11.2026 |
| Buzzer 3V3'te sesi yeterli mi? | evet | evet | 30.11.2026 |
| Yeşil/mavi LED 100 Ω ile yeterince parlak mı? | evet (değilse 47 Ω) | evet | 30.11.2026 |
| ESP32 kartının genişliği / breadboard yerleşimi | — | ESP32 masada (breadboard dışında), dişi-erkek kablolarla bağlı | 30.11.2026 |

> Ölçülen değer beklenenden farklıysa (ör. TOUCH aktif LOW çıktı) **önce bu dosya, sonra `config.h`** güncellenir.

---

## 9. Lehimli karta geçiş (Faz 6)

### 9.1 Yerleşim (7×9 cm çift yüzlü pertinaks)
- **ESP32 dişi header soketlerine** takılır, asla doğrudan lehimlenmez (arızada yedek kart takılır).
- Dirençler (LED ve buton), C1, C2 karta lehimlenir.
- **DS3231** karta dişi header ile takılır.
- AS608, OLED, RGB LED, butonlar, buzzer **erkek header grupları + dişi-dişi kablolarla** bağlanır (kapaktaki parçalar kolay sökülsün).
- Kartta bir **3V3 bara** ve bir **GND bara** (kalın lehim izi veya tel) oluşturulur; her modül grubunun 3V3 ve GND'si buradan alınır.
- Header gruplarının yanına pertinaks üzerine kalemle etiket yazılır (ör. `FP: V+ TX RX GND T Vt`). Elektrolitiklerin kutbu karta yazılır.
- ⛔ **Ters takma önlemi:** ESP32 dişi soketlere 180° ters takılabilir (VIN/3V3/GND başka ağlara düşer). Pertinaksa **"USB bu yönde →"** ve ESP32'nin **EN pini** konumunu, DS3231 soketine **VCC/GND** yönünü yaz. Modül kablolarını tek bir konnektör gövdesinde topla veya sıcak silikonla demetle ki yeniden takarken sıra karışmasın (OLED'de GND/VCC yer değiştirirse yanar). **Her soket takışından sonra** §7 ölçümlerini tekrarla.

### 9.2 Lehim kuralları
- Göz koruması kullan; lehimden önce topraklı bir metale dokunarak statik elektriği boşalt (mümkünse ESD bileklik). Lehimden sonra flaks artıklarını izopropil alkolle temizle.
- ⛔ **Lehim yaparken USB takılı olmaz, ESP32 ve modüller sokette olmaz.** DS3231'de söküm yapılırken pil çıkarılır.
- Havya standında durur; ortam havalandırılır; lehimden sonra eller yıkanır.
- ESP32 soketlerini lehimlerken hizalama için sokete **ESP32 yerine yedek erkek header** takılır; ısı ESP32'ye gitmez.
- Havya (ZD-721N) sıcaklık ayarsızdır: her noktaya **≤3 sn** temas, ince uç. İyi lehim **parlak ve koni** şeklindedir; mat/top şeklinde olan soğuk lehimdir, yeniden ısıtılır.
- Çift yüzlü pertinaksta delikler metalizedir: **iki yüz de** büyüteçle köprü için kontrol edilir.
- Açık lehim noktaları ve metal buton tırnakları **makaronla** yalıtılır. Kapaktaki modüllerin arkası ana karta değmeyecek şekilde **M3 aralayıcı** kullanılır.
- USB kablosuna kutu içinde gerilme önleyici (kablo bağı/düğüm) konur.

### 9.3 Lehim sonrası ilk enerji
1. Kart iletken olmayan bir yüzeyde (ahşap, karton) durur. **ESP32 ve modüller takılı değilken** multimetre: 3V3 bara–GND, VIN–GND arası kısa devre yok; komşu header pinleri arasında süreklilik yok.
2. Her hat, Bölüm 3'teki tabloya göre uçtan uca **"bip" testi** ile doğrulanır.
3. Yalnızca ESP32 takılır → USB → blink + 3V3 ölçümü.
4. Modüller Bölüm 6.2'deki sırayla, her seferinde USB çıkarılarak eklenir.
5. 2 saatlik çalışma testi (T15) kutu kapalıyken yapılır.

---

## 10. Bozulma riskleri tablosu

| Risk | Sonuç | Önlem | Önem |
|---|---|---|---|
| AS608'e 5 V | Sensör ve/veya GPIO bozulur | Yalnız 3V3; 5 V rayı yok; pinler yazıdan eşlenir | **Kritik** |
| OLED/DS3231'i 5 V'tan beslemek | SDA/SCL 5 V'a çekilir, GPIO21/22 bozulur | Yalnız 3V3 | **Kritik** |
| DS3231 + CR2032 + şarj devresi | Pil şişer/akar | 3V3 + şarj direncini sök | **Kritik** (5 V'ta) |
| OLED GND/VCC ters | OLED yanar | Kart yazısına bak (GND-VCC-SCL-SDA) | Yüksek |
| Elektrolitik ters | Isınma/patlama | Çizgili bacak GND'ye | Yüksek |
| LED dirençsiz | LED/GPIO zarar görür | Her renge direnç | Orta |
| Enerji varken kablo takmak | Kısa devre, anlık 5 V teması | Önce USB çıkar | Orta |
| Strapping pinine yük | Kart açılmaz / yükleme yapılamaz | 0/2/5/12/15 kullanılmaz | Orta |
| PNP buzzer + 5 V | Buzzer susmaz, GPIO'ya sızıntı | Buzzer VCC = 3V3 | Orta |
| Zayıf USB kablo/adaptör | Brownout, rastgele yeniden başlama | Kaliteli kablo, ≥1 A adaptör, C1/C2 | Orta |
| Butona basılıyken pin OUTPUT | Pin GND'ye kısa devre | Seri 1 kΩ | Düşük |
| Metal buton tırnağının gövdeye değmesi | Sürekli basılı okuma / kısa devre | Makaron, süreklilik ölçümü | Düşük |
| ESP32'yi doğrudan lehimlemek | Isı hasarı, değiştirilemez | Dişi header soket | Orta |

---

## 11. Doğrulanamayan bilgiler (kart gelince kontrol edilecek) ve kaynaklar

**Doğrulanamayanlar:** AS608'in Robo90'daki tipinin TOUCH pini olup olmadığı ve pin sırası · TOUCH aktif seviyesi (çoğunluk HIGH) · AS608 tepe akımı · buzzer modülünün transistör tipi (fotoğraftan NPN, HIGH-aktif) ve pin sırası · ESP32 kartının USB çipi, regülatörü ve genişliği · OLED üzerindeki pull-up değerleri · DS3231 kartının ZS-042 ile birebir aynı olup olmadığı · 16 mm butonların LED'siz olduğu.

**Kaynaklar:**
- Ürün sayfaları: Bölüm 1'deki bağlantılar.
- ATK-AS608 pin tanımları (Vi, Tx, Rx, GND, WAK aktif HIGH, Vt 3,3 V): https://cloud.tencent.cn/developer/article/1783748
- AS608 / ZFM genel bilgi: https://voltdocs.dev/components/sensor.biometric.as608/ · https://www.elecrow.com/wiki/rectangle-capacitive-fingerprint-scanner-breathing-light-fingerprint-as608-sensor.html · https://electropeak.com/learn/interfacing-fpm10a-as608-optical-fingerprint-reader-sensor-module-with-arduino/
- DS3231 şarj devresi: https://protosupplies.com/?p=11953 · https://forum.arduino.cc/t/ds3231-cr2032-vs-lir2032-warning-is-your-module-killing-the-battery/557346
- ESP32 pinout: https://lastminuteengineers.com/esp32-pinout-reference/ · https://mischianti.org/doit-esp32-devkit-v1-high-resolution-pinout-and-specs/
- Espressif donanım tasarım kontrol listesi (≥500 mA, strapping 0/2/5/12/15, GPIO6–11, 34–39, 16/17 PSRAM): https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html
- Brownout: https://www.universal-solder.ca/troubleshooting-esp32-brownout/
