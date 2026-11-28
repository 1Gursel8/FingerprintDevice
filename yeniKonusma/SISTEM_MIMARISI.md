> ⚠ GEÇERSİZ — ESKİ PLAN. Güncel kararlar `Planlama/KARARLAR.md`; bkz. `_GECERSIZ_OKU_BENI.md`.

# SİSTEM MİMARİSİ: Parmak İzi Yoklama ve Sınav Oturma Sistemi

> Bu dosya **kodun nasıl yazılacağının tek doğru kaynağıdır.** Donanım ve pinler `DEVRE_YAPISI.md`'de, hedefler ve plan `PROJE.md`'de, testler `TESTLER.md`'dedir.
> Bölüm 1'deki kararlar kullanıcıyla birlikte alındı. Bir karar değişecekse önce kullanıcıya sorulur, sonra bu dosya, sonra kod güncellenir.

## İçindekiler
1. [Kararlar](#1-kararlar)
2. [Büyük resim](#2-büyük-resim)
3. [Repo yapısı ve araçlar](#3-repo-yapısı-ve-araçlar)
4. [Firmware](#4-firmware)
5. [İş kuralları (saf C++ kütüphaneleri)](#5-iş-kuralları)
6. [Veri dosyaları](#6-veri-dosyaları)
7. [Web paneli ve cihaz API'si](#7-web-paneli-ve-cihaz-apisi)
8. [Python alıcı](#8-python-alıcı)
9. [Seri port komutları](#9-seri-port-komutları)
10. [Geliştirme sırası](#10-geliştirme-sırası)
11. [Kodlama kuralları](#11-kodlama-kuralları)
12. [Sonra eklenebilecekler](#12-sonra-eklenebilecekler)

---

## 1. Kararlar

| # | Konu | Karar |
|---|---|---|
| K1 | Kablosuz ağ | ESP32 **kendi Wi-Fi ağını açar** (AP): ad `Yoklama-<cihaz_id>`, WPA2 şifreli. Hocanın laptopu bu ağa bağlanır. Cihazın adresi sabittir: `192.168.4.1`. İnternet gerekmez. |
| K2 | Hocanın sitesi | **ESP32'nin içinde** çalışan web paneli. Hoca laptopun tarayıcısından `http://192.168.4.1` adresini açar. Ek donanım gerekmez. |
| K3 | Bilgisayara aktarım | Laptoptaki **Python alıcı**, kayıtları cihazdan **her saniye çeker** (`GET /api/kayitlar?sonra=<son_no>`), Excel'e yazar ve monitörde canlı liste gösterir. Laptop kapalıyken cihaz kayıt tutmaya devam eder; alıcı açılınca kaldığı yerden çeker. |
| K4 | Oturum başlatma | **Otomatik mod yoktur.** Hoca panelden bir dersi **Ders** ya da **Sınav** olarak başlatır; oturum o anda başlar. Hoca "Bitir"e basınca ya da süre + 15 dk dolunca oturum kapanır. Aynı anda tek oturum açık olur. |
| K5 | Ders kuralları | Giriş: başlangıçtan sonraki ilk 10 dk **ZAMANINDA**, 10–15 dk **GEÇ**, 15 dk'dan sonra giriş alınmaz. Çıkış: bitiş + 15 dk'ya kadar okutulur; derste kalış süresi ders süresinin %70'inden azsa **ERKEN ÇIKIŞ** (devamsız). Oturum kapanınca: hiç girmeyen, erken çıkan ve çıkış okutmayan **DEVAMSIZ** sayılır. |
| K6 | Sınav kuralları | Sınav başlatılınca ilk 15 dk giriş alınır. Giriş okutması hem **yoklamadır** hem de öğrenciye **oturma yeri** verir. Girişten sonraki okutma **TESLİM**'dir. Oturum kapanınca hiç girmeyen **DEVAMSIZ**, girip teslim okutmayan **TESLİM YOK** olarak işaretlenir. |
| K7 | Sınav salonu | Sabit salon: **6 sıra × 4 sütun = 24 masa**, her masada **2 kişi** yan yana (48 koltuk). Salon düzeni ekleme şimdilik yok. |
| K8 | Oturma kuralı | Bir öğrenci, komşusu şu durumlardaysa oraya oturtulmaz: **numara farkı ≤ 2**, **aynı proje grubu**, **önceki sınavların birinde aynı masada oturmuş**. Komşular: aynı masadaki eş, yan masada bitişik oturan kişi, tam önündeki ve arkasındaki koltuk. Uygun koltuklardan biri rastgele seçilir; hiç uygun koltuk yoksa çakışması en az olanlardan biri seçilir. |
| K9 | Öğrenci kaydı | Panelden: numara, ad, soyad, proje grubu, dersler girilir; öğrenci parmağını iki kez okutur. Aynı parmak ikinci kez kaydedilemez. |
| K10 | Veri saklama | ESP32'nin dahili flash belleğinde (LittleFS dosya sistemi; ek parça gerekmez) düz metin dosyaları: öğrenciler, dersler, tüm kayıtlar (yalnız sona ekleme), önceki sınav eşleri, açık oturum, ayarlar. |
| K11 | Saat | DS3231 RTC. İnternet olmadığı için saat panelden **"Saati eşitle"** ile laptopun saatine eşitlenir. |
| K12 | Yazılım yapısı | Firmware Arduino çatısında, **`loop()` içinde bloklamayan bir durum makinesi** + asenkron web sunucusu. İş kuralları ve oturma algoritması **saf C++** kütüphanelerdedir ve bilgisayarda test edilir. |
| K13 | Platform | PlatformIO, resmî `espressif32` 6.x (Arduino-ESP32 **2.0.17**). Kütüphaneler: Adafruit Fingerprint, U8g2, RTClib, ArduinoJson 7, ESPAsyncWebServer + AsyncTCP (ESP32Async). |
| K14 | Ekran | OLED U8g2 ile, Türkçe harfleri gösteren fontla. |

---

## 2. Büyük resim

```
   ┌──────────────── ESP32 cihazı (sınıf kapısı) ────────────────┐
   │  AS608 ──► okutma ──► kurallar ──► kayitlar.csv ──► OLED/LED/bip
   │                         ▲   (önce flash belleğe)             │
   │  Web paneli (192.168.4.1) ── hoca: ders/sınav başlat, öğrenci │
   │                                kaydet, dersler, saat           │
   │  Wi-Fi ağı: Yoklama-D1                                        │
   └───────────────▲───────────────────────────▲──────────────────┘
                   │ tarayıcı                  │ her 1 sn: GET /api/kayitlar?sonra=N
   ┌───────────────┴───────────────────────────┴──────────────────┐
   │  Hocanın laptopu (Windows), Yoklama-D1 ağına bağlı            │
   │  • Tarayıcıda panel                                           │
   │  • Python alıcı: kayıtları çeker → Excel + canlı liste        │
   └───────────────────────────────────────────────────────────────┘
```

**İlkeler**
1. **Kararları cihaz verir** (zamanında/geç/devamsız, oturma yeri). Alıcı yalnızca saklar ve gösterir.
2. **Önce flash belleğe yaz, sonra geri bildirim ver.** Öğrenci yeşil ışığı gördüyse kaydı kalıcıdır.
3. **Okutma hiçbir zaman ağı beklemez.** Cihaz kayıtları göndermez; alıcı istediğinde çeker.
4. **İş kuralları saf C++'tır:** saati parametre olarak alır, rastgeleliği dışarıdan alır, Arduino'ya bağımlı değildir.
5. **Dosyalara yalnızca `loop()` yazar.** Web istekleri dosya okuyabilir ama yazma işini komut olarak `loop()`'a bırakır.

---

## 3. Repo yapısı ve araçlar

Windows'ta proje yolu **ASCII ve boşluksuz** olmalı (ör. `C:\proje\yoklama`).

```
yoklama/
├── CLAUDE.md  ILERLEME.md  PROJE.md  DEVRE_YAPISI.md  DEVRE.png  SISTEM_MIMARISI.md
├── TESTLER.md  TESTLER.pdf  REHBER.md  PROJE_REHBERI.pdf  EKLENECEK_SONRA.md
├── firmware/
│   ├── platformio.ini
│   ├── src/
│   │   ├── main.cpp          ← setup(), loop(): durum makinesi
│   │   ├── config.h          ← pinler (DEVRE_YAPISI.md §3) ve sabitler
│   │   ├── sensor.{h,cpp}    ← AS608: okutma, kayıt, silme
│   │   ├── ekran.{h,cpp}     ← OLED, RGB LED, buzzer, butonlar
│   │   ├── saat.{h,cpp}      ← DS3231
│   │   ├── depo.{h,cpp}      ← LittleFS dosyaları
│   │   ├── oturum.{h,cpp}    ← açık oturum, öğrencilerin durumu, kapanış
│   │   ├── web.{h,cpp}       ← Wi-Fi AP, web sunucusu, API
│   │   └── komut.{h,cpp}     ← seri port komutları
│   ├── lib/
│   │   ├── kurallar/         ← saf C++ (Arduino.h yok): ders ve sınav kuralları
│   │   └── oturma/           ← saf C++ (Arduino.h yok): salon ve yer atama
│   ├── data/                 ← LittleFS imajı
│   │   ├── www/index.html  app.js  style.css
│   │   ├── ogrenciler.csv  dersler.csv  yanyana.csv
│   │   └── ayarlar.ornek.json   ← ayarlar.json bundan kopyalanır (commit edilmez)
│   ├── examples/<modul>/main.cpp   ← Faz 1 modül test programları
│   └── test/test_kurallar/  test_oturma/
├── receiver/
│   ├── app.py  cekici.py  excel_yaz.py
│   ├── templates/canli.html
│   ├── requirements.txt  baslat.bat
│   ├── veri/              ← kayitlar.jsonl, Excel dosyaları (commit edilmez)
│   └── tests/test_alici.py
├── tools/sahte_cihaz.py   ← ESP32 olmadan alıcıyı test eder
├── araclar/               ← belge araçları (devre_ciz.py, sekiller.py, md_pdf.py, test_verisi_uret.py)
├── test_verileri/ornek/   ← sentetik test verisi
└── docs/  kaynaklar.md  test_sonuclari.md  fotograflar/
```

**`.gitignore`:** `.pio/`, `.vscode/`, `__pycache__/`, `.venv/`, `receiver/veri/`, `firmware/data/ayarlar.json`, `platformio-device-monitor-*.log`, `sekiller/`, `test_verileri/*` (`ornek/` hariç). **`.gitattributes`:** `*.csv text eol=lf`, `*.json text eol=lf`, `*.jsonl text eol=lf`.

### 3.1 `firmware/platformio.ini`
```ini
[env:esp32dev]
platform = espressif32 @ ^6.9.0        ; ilk başarılı derlemeden sonra tam sürüm yazılır (pio pkg list)
board = esp32dev
framework = arduino
monitor_speed = 115200
monitor_filters = esp32_exception_decoder
board_build.filesystem = littlefs
board_build.partitions = huge_app.csv  ; 3 MB uygulama + ≈900 KB LittleFS
build_unflags = -std=gnu++11
build_flags = -std=gnu++17
lib_deps =
    adafruit/Adafruit Fingerprint Sensor Library @ ^2.1.3
    olikraus/U8g2 @ ^2.35.19
    adafruit/RTClib @ ^2.1.4
    bblanchon/ArduinoJson @ ^7.2.0
    ESP32Async/ESPAsyncWebServer @ ^3.6.0
    ESP32Async/AsyncTCP @ ^3.3.2

[env:native]                            ; bilgisayarda birim testleri (Windows: MSYS2 g++)
platform = native
test_framework = unity
build_flags = -std=gnu++17
test_build_src = no
```
- İlk başarılı derlemeden sonra `pio pkg list`'teki tam sürümler buraya yazılır; sonra izinsiz güncellenmez.
- LED için Arduino-ESP32 2.0.17 API'si: `ledcSetup(kanal, 5000, 8)`, `ledcAttachPin(pin, kanal)`, `ledcWrite(kanal, deger)`.
- Faz 1 örnek programını derlemek için `platformio.ini`'nin başına geçici olarak `[platformio]` + `src_dir = examples/<modul>` yazılır, iş bitince silinir.

### 3.2 `receiver/requirements.txt`
```
flask>=3.0
openpyxl>=3.1
requests>=2.31
pytest>=8.0
```
Python 3.11+.

---

## 4. Firmware

### 4.1 Modüller
| Dosya | Görev |
|---|---|
| `config.h` | Pinler (`DEVRE_YAPISI.md` §3'teki blok birebir), sabitler: `GIRIS_PENCERESI_DK=15`, `ZAMANINDA_DK=10`, `CIKIS_EK_DK=15`, `CIFT_OKUTMA_DK=5`, `MIN_KALIS_YUZDE=70`, `GERI_BILDIRIM_MS=2000`, `KAYIT_ZAMANASIMI_MS=20000` |
| `sensor` | AS608'i başlatır (`Serial2.begin(57600, SERIAL_8N1, 16, 17)`, `verifyPassword()`, `getParameters()`); parmak algılar (TOUCH pini HIGH olunca, TOUCH yoksa 100 ms'de bir `getImage()`); `image2Tz(1)` + `fingerSearch(1)` ile şablon numarası ve skor döndürür; kayıt (iki okutma) ve silme adımlarını yürütür |
| `ekran` | OLED (U8g2), RGB LED (LEDC), buzzer, iki buton; mesajı belirli süre gösterip bekleme ekranına döner; bip desenlerini `millis()` ile çalar |
| `saat` | DS3231'den şimdiki zamanı okur; `ayarla(epoch)` |
| `depo` | LittleFS: öğrenci/ders listesini RAM'e yükler, kaydeder; `kayitlar.csv`'ye satır ekler; `yanyana.csv`'yi okur/ekler; açık oturumu `oturum.json`'a yazar |
| `oturum` | Açık oturum (tür, ders, başlangıç, bitiş), her öğrencinin durumu, sınav koltukları; okutmayı kurallara gönderir, sonucu kaydeder; süre dolunca kapatır |
| `web` | Wi-Fi AP'yi açar; panel dosyalarını ve API'yi sunar (§7) |
| `komut` | Seri port komutları (§9) |

### 4.2 Ana döngü
`setup()`: buzzer sessiz → `Serial` → LittleFS → I²C (`Wire.begin(21,22)`) → OLED → RTC → öğrenci ve ders listeleri RAM'e → açık oturum varsa geri yükle (§4.6) → sensör → Wi-Fi AP + web sunucusu.

`loop()` her turda sırayla (hiçbiri bloklamaz):
1. Web'den gelen komut varsa uygula (`komutKuyrugu`, FreeRTOS kuyruğu, uzunluk 8): oturum başlat/bitir, öğrenci kaydı başlat/iptal/sil, ders ekle/sil, saat ayarla.
2. Seri port komutlarını oku.
3. Oturum süresi dolduysa kapat (§4.5).
4. Durum makinesini çalıştır (§4.3).
5. Ekranı ve LED/bip zamanlamasını güncelle.

Web istekleri (asenkron, ayrı görevde) **dosyaya yazmaz**: okuma yapan istekler dosyaları `dosyaKilidi` (FreeRTOS mutex) altında okur; değiştiren istekler `komutKuyrugu`'na komut bırakıp hemen `202` döner. `loop()` da dosyaya yazarken aynı kilidi alır.

### 4.3 Durum makinesi
```
BEKLEME ──parmak──► OKUTMA (ara, karar ver, kaydet) ──► SONUC (2 sn ekran) ──► BEKLEME
BEKLEME ──panelden "öğrenci kaydı"──► KAYIT_1 ──► KAYIT_KALDIR ──► KAYIT_2 ──► BEKLEME
         (her adım 20 sn; BTN2 veya panelden iptal → BEKLEME, yarım kayıt kalmaz)
Sensör yanıt vermezse: HATA ekranı, 5 sn'de bir yeniden dene (panel ve seri port çalışmaya devam eder)
```
- SONUC ekranındayken gelen yeni okutma hemen işlenir. Parmak kalkmadan aynı okutma ikinci kez işlenmez.
- BTN1: basılınca 3 sn boyunca cihaz bilgisi gösterilir (Wi-Fi adı, IP, açık oturum). BTN2: kayıt sırasında iptal.

### 4.4 Okutma akışı
1. Sensör şablon numarasını ve skoru verir (bulunamazsa "Tanınmadı").
2. Şablon numarası RAM'deki öğrenci listesinde aranır. Listede yoksa "Tanınmadı".
3. Açık oturum yoksa "Açık oturum yok" (kayıt yazılmaz).
4. Öğrenci oturumun dersine kayıtlı değilse **RED / KAYITSIZ**.
5. Kural kütüphanesi kararı verir (§5.1, §5.2); sınav girişinde oturma kütüphanesi koltuk seçer (§5.3).
6. Karar bir kayıt gerektiriyorsa (GİRİŞ, ÇIKIŞ, RED) `kayitlar.csv`'ye satır eklenir; **sonra** ekran/LED/bip.
7. "Zaten kaydınız var" gibi bilgi mesajları kayıt yazmaz.

Hedef: parmak koyulduktan geri bildirime **< 1,5 sn**.

### 4.5 Oturum yaşam döngüsü
- **Başlatma** (panelden veya seri porttan): tür (`DERS`/`SINAV`), ders kodu. `baslangic = şimdi`, `bitis = baslangic + dersin süresi`. Oturum kimliği: `<YYYYMMDD>-<HHMM>-<DERS>-<D|S>` (ör. `20261120-1300-BLM4021-D`). Açık oturum `oturum.json`'a yazılır.
- Açık oturum varken yeni oturum başlatılamaz (önce Bitir).
- **Kapanış:** hoca "Bitir"e basınca ya da `şimdi > bitis + 15 dk` olunca. Kapanışta:
  1. O derse kayıtlı her öğrenci için bir **SONUÇ** kaydı yazılır (§5.1, §5.2'deki gün sonucu).
  2. Sınavsa, aynı masada oturan çiftler `yanyana.csv`'ye eklenir.
  3. `oturum.json` silinir.
- Saat panelden ya da seri porttan değiştirilirse kapanış kontrolü hemen yapılır.

### 4.6 Yeniden başlatma
`oturum.json` varsa açık oturum geri kurulur: `kayitlar.csv`'de bu oturuma ait satırlar okunarak her öğrencinin giriş/çıkış durumu ve sınav koltukları yeniden oluşturulur. Böylece cihaz yeniden başlasa da öğrenciye yeni koltuk verilmez ve çift giriş yazılmaz. Süresi dolmuşsa hemen kapanır.

### 4.7 Ekran ve geri bildirim
| Durum | LED | Bip | OLED |
|---|---|---|---|
| ZAMANINDA, KATILDI, sınav girişi, TESLİM | Yeşil | 1 kısa | Ad soyad + numara + durum + saat (sınavda koltuk büyük puntoyla, ör. `C2-Sol`) |
| GEÇ | Sarı | 2 kısa | Ad soyad + numara + `GEÇ` + saat |
| ERKEN ÇIKIŞ, Yoklama kapandı | Kırmızı | 1 uzun | Ad soyad + numara + mesaj |
| Tanınmadı | Kırmızı | 2 kısa | `Tanınmadı` |
| Zaten kaydınız var, kayıtsız ders, açık oturum yok | Sarı | yok | Mesaj |
| Bekleme | Sönük mavi | — | Oturum (Ders/Sınav, ders kodu), saat, giren sayısı |
| Öğrenci kaydı | Mavi yanıp söner | adım başına 1 kısa | Kayıt adımı |

Okutma sonucu ekranı (128×64, 2 sn gösterilir, sonra bekleme ekranı):
```
Ders: Ahmet Yılmaz        Sınav: Ayşe Demir
       99011001                  99011002
       ZAMANINDA                 Koltuk:
       13:04                     C2-Sol   (büyük punto)
```
Ad soyad satıra sığmazsa soyadı kısaltılır (`Ahmet Y.`).

- OLED: `U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE)`, `oled.enableUTF8Print()`, Türkçe harfleri kapsayan `_te` sonekli fontlar (ör. `u8g2_font_6x13_te`), koltuk için büyük font (`u8g2_font_logisoso24_tr`). Font Faz 1'de test ekranıyla doğrulanır.
- Buzzer: `setup()`'ın ilk satırında pin sessiz seviyeye çekilir (`BUZZER_AKTIF_SEVIYE`, `DEVRE_YAPISI.md` §3).
- İsim kısaltılırken UTF-8 harfin ortasından bölünmez.

### 4.8 Öğrenci kaydı (panelden)
1. Panelde form: numara (5–12 rakam), ad, soyad, proje grubu (boş olabilir), dersler (listeden seçilir).
2. Cihaz `KAYIT_1`'e geçer: OLED "Parmağınızı okutun (1/2)".
3. İlk okutmadan sonra sensörde arama yapılır; parmak zaten kayıtlıysa iptal: "Bu parmak zaten <numara> numarasına kayıtlı".
4. "Parmağınızı kaldırın" → "Tekrar okutun (2/2)" → `createModel()` (uyuşmazsa adım 2'ye döner) → ilk boş şablon numarasına `storeModel()`.
5. Öğrenci `ogrenciler.csv`'ye eklenir. Panel adımları `/api/durum` içindeki `kayit` alanından izler.
6. Silme: panelden; önce sensörden `deleteModel()`, sonra listeden çıkarılır.

### 4.9 Bellek ve sağlamlık
- Öğrenci listesi RAM'de sabit boyutlu dizide (en fazla 200). Okutmada dosya okunmaz.
- Büyük `String` birleştirmesi yok; `snprintf` ve ArduinoJson 7.
- `delay()` yalnız Faz 1 test programlarında.

---

## 5. İş kuralları

Kütüphaneler: `lib/kurallar/kurallar.{h,cpp}`, `lib/oturma/oturma.{h,cpp}`. **`Arduino.h` içermez.** Zamanlar oturum başlangıcından itibaren **dakika** (`int`) olarak verilir.

```cpp
namespace kurallar {
enum class Olay  { GIRIS, CIKIS, RED, BILGI };   // BILGI: kayıt yazılmaz
enum class Durum { ZAMANINDA, GEC, KATILDI, ERKEN_CIKIS, KAPANDI, KAYITSIZ,
                   ZATEN_KAYITLI, TAMAMLANDI, SINAVA_GIRDI, TESLIM };
enum class Sonuc { ZAMANINDA, GEC, DEVAMSIZ, SINAVA_GIRDI, TESLIM_YOK };

struct OgrenciDurumu { bool giris = false; int giris_dk = 0; Durum giris_durumu = Durum::ZAMANINDA;
                       bool cikis = false; Durum cikis_durumu = Durum::KATILDI; };
struct Karar { Olay olay; Durum durum; int kalis_dk = -1; };

// t: oturum başlangıcından bu yana geçen dakika (saniyeler atılır). sure: ders süresi (dk)
Karar dersOkutmasi(const OgrenciDurumu& o, int t, int sure);
Karar sinavOkutmasi(const OgrenciDurumu& o, int t);
Sonuc dersSonucu(const OgrenciDurumu& o);     // oturum kapanışında
Sonuc sinavSonucu(const OgrenciDurumu& o);
}
```
Derse kayıtlı olmama kontrolü (`RED / KAYITSIZ`) kütüphaneden önce, `oturum` modülünde yapılır.

### 5.1 Ders
`t` = başlangıçtan bu yana dakika, `sure` = ders süresi.

| Öğrencinin durumu | Koşul | Karar |
|---|---|---|
| Giriş yok | `t < 10` | GİRİŞ / ZAMANINDA |
| Giriş yok | `10 ≤ t < 15` | GİRİŞ / GEÇ |
| Giriş yok | `t ≥ 15` | RED / KAPANDI ("Yoklama kapandı") |
| Giriş var, çıkış yok | `t − giris_dk < 5` | BİLGİ / ZATEN_KAYITLI |
| Giriş var, çıkış yok | aksi | ÇIKIŞ (aşağıdaki hesap) |
| Giriş ve çıkış var | — | BİLGİ / TAMAMLANDI |

Çıkış hesabı: `kalis = min(t, sure) − giris_dk`. `kalis × 100 < 70 × sure` ise ÇIKIŞ / ERKEN_CIKIS, değilse ÇIKIŞ / KATILDI.

Oturum `t > sure + 15` olunca kapanır (§4.5). **Ders sonucu** (`dersSonucu`):
- Giriş yok → DEVAMSIZ
- Giriş var, çıkış yok → DEVAMSIZ
- Çıkış ERKEN_CIKIS → DEVAMSIZ
- Çıkış KATILDI → giriş durumu (ZAMANINDA veya GEÇ)

### 5.2 Sınav
| Öğrencinin durumu | Koşul | Karar |
|---|---|---|
| Giriş yok | `t < 15` | GİRİŞ / SINAVA_GIRDI (koltuk atanır) |
| Giriş yok | `t ≥ 15` | RED / KAPANDI ("Sınav girişi kapandı") |
| Giriş var, teslim yok | `t − giris_dk < 5` | BİLGİ / ZATEN_KAYITLI (koltuk yeniden gösterilir) |
| Giriş var, teslim yok | aksi | ÇIKIŞ / TESLIM |
| Teslim var | — | BİLGİ / TAMAMLANDI |

Oturum `t > sure + 15` olunca kapanır. **Sınav sonucu:** giriş yok → DEVAMSIZ; giriş var, teslim yok → TESLIM_YOK; teslim var → SINAVA_GIRDI.

### 5.3 Oturma
```cpp
namespace oturma {
constexpr int SIRA = 6, SUTUN = 4, KOLTUK = SIRA * SUTUN * 2;   // 48
struct Ogrenci { int64_t numara; std::string grup; };
using Rng = std::function<uint32_t()>;
std::string koltukAdi(int k);                      // 0 → "A1-Sol", 1 → "A1-Sag", ... 47 → "F4-Sag"
std::vector<int> komsular(int k);
bool cakisir(const Ogrenci& a, const Ogrenci& b, const std::set<std::pair<int64_t,int64_t>>& eskiEsler);
int  koltukAta(const std::vector<int>& dolu /*koltuk→öğrenci indeksi, -1 boş*/,
               const std::vector<Ogrenci>& ogrenciler, int yeni,
               const std::set<std::pair<int64_t,int64_t>>& eskiEsler, Rng rng);   // -1: salon dolu
}
```
- **Koltuk numarası:** `k = (sira × 4 + sutun) × 2 + taraf`; sıra A–F (A en önde), sütun 1–4, taraf Sol/Sağ.
- **Komşular:** aynı masadaki eş; yan masada bitişik koltuk (Sağ taraf → sağdaki masanın Sol'u, Sol taraf → soldaki masanın Sağ'ı); aynı sütun ve taraftaki önündeki ve arkasındaki koltuk.
- **Çakışma:** `|a.numara − b.numara| ≤ 2` **veya** (grup boş değil ve aynı grup) **veya** {a, b} `eskiEsler` içinde.
- **Atama:** boş koltuklardan komşularıyla hiç çakışmayanlar arasından rastgele (`rng() % aday`). Hiç yoksa çakışma sayısı en az olanlardan rastgele. Salon doluysa `-1` → RED, "Salon dolu".
- Firmware'de `rng = esp_random`; testte sabit tohumlu üreteç.
- `eskiEsler`: `yanyana.csv`'deki çiftler (her sınav kapanışında aynı masadaki öğrenciler eklenir).

### 5.4 Zorunlu birim testleri
`TESTLER.md` §5'teki B01–B06 tabloları: her kural satırı ve sınırlar (`t` = 9/10, 14/15; çift okutma 4/5 dk; kalış tam %70), sonuç hesabı, komşuluk, çakışma, atama (salon dolu, tek uygun koltuk, hiç uygun yok → en az çakışma, tekrarlanabilirlik), 25 öğrencilik istatistik testi.

---

## 6. Veri dosyaları

LittleFS kökünde, hepsi **UTF-8, `;` ayırıcı, satır sonu `\n`**, ilk satır başlık.

**`ogrenciler.csv`**
```
sablon_id;numara;ad;soyad;grup;dersler
1;99011001;Ahmet;Yılmaz;P1;BLM4021|BLM3011
```
`dersler` `|` ile ayrılır; `grup` boş olabilir; ad/soyadda `;` ve `|` olamaz.

**`dersler.csv`**
```
kod;ad;sure_dk
BLM4021;Gömülü Sistemler;100
```

**`kayitlar.csv`** (yalnız sona ekleme; `no` 1'den başlar ve artar; açılışta son satırdan devam edilir)
```
no;zaman;oturum;tur;ders;numara;ad;soyad;olay;durum;koltuk;kalis_dk
17;2026-11-20T13:04:12;20261120-1300-BLM4021-D;DERS;BLM4021;99011001;Ahmet;Yılmaz;GIRIS;ZAMANINDA;;
```
- `olay`: `GIRIS`, `CIKIS`, `RED`, `SONUC`. `durum`: §5'teki karar ya da sonuç adı.
- Tanınmayan parmaklar kaydedilmez.

**`yanyana.csv`**: `numara1;numara2` (küçük numara önce).

**`oturum.json`** (yalnız açık oturum varken): `{"oturum":"…","tur":"DERS","ders":"BLM4021","baslangic":"2026-11-20T13:00:00","sure":100}`

**`ayarlar.json`**: `{"cihaz_id":"D1","wifi_sifre":"yoklama123"}`. Repoda yalnız `ayarlar.ornek.json` bulunur.

---

## 7. Web paneli ve cihaz API'si

Panel: `data/www/` altında tek sayfa (`index.html`, `app.js`, `style.css`, düz JavaScript). Sayfa açıkken her saniye yalnız `/api/durum`'u sorgular. Ağ WPA2 şifreli olduğu için panelde ayrıca şifre yoktur.

**Panel bölümleri**
- **Oturum:** ders seçip "Ders başlat" veya "Sınav başlat", "Bitir", kalan süre; canlı liste (saat, numara, ad soyad, durum); gelmeyenler; sınavda 6×4 masa ızgarası (dolu koltuklarda numara).
- **Öğrenciler:** liste, "Yeni öğrenci" (kayıt adımları canlı), sil.
- **Dersler:** liste, ekle (kod, ad, süre), sil.
- **Cihaz:** saat ve "Saati eşitle" (tarayıcı saatini gönderir), şablon sayısı, kayıt sayısı, CSV indir.

| Uç nokta | Metot | Görev |
|---|---|---|
| `/api/durum` | GET | `{"saat","kalan_dk","sablon","kayit_no","sensor_ok","mesaj","oturum":{…}|null,"kayit":{"adim","mesaj"}|null}`. `oturum`: tür, ders ve derse kayıtlı **her öğrenci için tek satır özet** (numara, ad soyad, durum, koltuk); ham kayıtlar bu cevaba konmaz (`/api/kayitlar`'dan alınır). `kayit.adim`: `okut1`, `kaldir`, `okut2`, `tamam`, `hata`, `iptal` |
| `/api/oturum/baslat` | POST | `{"tur":"DERS"|"SINAV","ders":"BLM4021"}` |
| `/api/oturum/bitir` | POST | — |
| `/api/ogrenciler` | GET | Öğrenci listesi |
| `/api/kayit/baslat` | POST | `{"numara","ad","soyad","grup","dersler":["BLM4021"]}` |
| `/api/kayit/iptal` | POST | — |
| `/api/ogrenciler?numara=` | DELETE | Öğrenciyi ve şablonunu sil |
| `/api/dersler` | GET / POST / DELETE | Ders listesi; ekle `{"kod","ad","sure_dk"}`; sil `?kod=` |
| `/api/saat` | POST | `{"epoch": <saniye, UTC>}` → RTC'ye yerel saat (UTC+3) yazılır |
| `/api/kayitlar?sonra=N` | GET | `no > N` olan en fazla 100 kayıt (JSON dizi). Alıcı bunu kullanır |
| `/indir/kayitlar.csv`, `/indir/ogrenciler.csv` | GET | Dosyanın kendisi; Excel için kayıtlar dosyasının başına UTF-8 BOM eklenir |

Değiştiren istekler `202` döner; sonuç bir sonraki `/api/durum` sorgusunda görünür (ör. ders zaten açıksa `durum.mesaj`).

---

## 8. Python alıcı

**Çalıştırma (Windows):** laptop `Yoklama-D1` ağına bağlanır → `cd receiver` → `.venv\Scripts\Activate.ps1` → `python app.py` (veya `baslat.bat`). Monitörde `http://127.0.0.1:5050` açılır.

- **`cekici.py`:** arka plan iş parçacığı; her saniye `GET http://192.168.4.1/api/kayitlar?sonra=<son_no>` (zaman aşımı 2 sn). Gelen kayıtları `veri/kayitlar.jsonl`'e ekler; `son_no` açılışta bu dosyanın son satırından okunur. Cihaz yoksa sessizce bekler, canlı sayfada "Cihaza bağlı değil" gösterir. Aynı `no` iki kez gelirse ikincisi atlanır.
- **`excel_yaz.py`:** her oturum için `veri/yoklama_<oturum>.xlsx`: **Kayitlar** sayfası (saat, numara, ad, soyad, olay, durum, koltuk, kalış) ve **Ozet** sayfası (oturumun SONUÇ kayıtları: numara, ad, soyad, sonuç; renkli). Dosya Excel'de açıksa (`PermissionError`) kayıt kaybolmaz; 10 sn sonra yeniden denenir ve canlı sayfada uyarı çıkar.
- **`app.py`:** Flask, `127.0.0.1:5050`. `GET /` canlı sayfa (1 sn'de bir `/api/liste`), `GET /api/liste` son oturumun kayıtları ve sayaçları (giren, geç, devamsız). Excel dosyaları `receiver/veri/` klasöründedir.
- **`tools/sahte_cihaz.py`:** ESP32'nin `/api/kayitlar` ucunu taklit eden küçük Flask sunucusu (`127.0.0.1:8080`); alıcı `--cihaz http://127.0.0.1:8080` ile ona bağlanır. Donanımsız test içindir.
- **Testler (`pytest`):** tekrar gelen kaydın bir kez yazılması, `son_no`'nun kaldığı yerden devam etmesi, Özet'in SONUÇ kayıtlarından kurulması, Excel kilitliyken kaybın olmaması.

---

## 9. Seri port komutları

`loop()` içinde satır satır okunur (115200 baud). Donanımsız test ve hata ayıklama içindir.

| Komut | Etki |
|---|---|
| `durum` | Oturum, saat, şablon sayısı, kayıt no, boş bellek |
| `okut <sablon_id>` | Sahte okutma (sensör olmadan tüm akış çalışır) |
| `ders <KOD>` / `sinav <KOD>` / `bitir` | Oturum başlat / bitir |
| `saat <YYYY-MM-DD> <HH:MM>` | RTC'yi ayarla |
| `kaydet <numara> <ad> <soyad> <DERS1,DERS2> [grup]` | Öğrenci kaydını başlat (gerçek sensörle) |
| `sil <numara>` | Öğrenciyi ve şablonunu sil |
| `ogrenciler` / `kayitlar [n]` | Listeleri yazdır (son n kayıt) |
| `sensor` / `i2c` | Sensör bilgisi / I²C taraması |

---

## 10. Geliştirme sırası

| Faz | Yazılacaklar |
|---|---|
| 0 | `platformio.ini`, boş `main.cpp`, boş native test, `.gitignore`, `receiver/` iskeleti |
| 1 | `firmware/examples/`: sensör, OLED + Türkçe font, RTC, LED, buzzer, butonlar, I²C tarayıcı |
| 2 | `lib/kurallar`, `lib/oturma` + native testler; `depo`, `saat`, `komut` (seri komutlar) |
| 3 | `sensor`, `ekran`, `oturum`, durum makinesi; uçtan uca Ders (seri porttan oturum başlatma, `okut` ve öğrenci kaydı) |
| 4 | `web` (AP, API, panel) ve Python alıcı (çekici, Excel, canlı sayfa, sahte cihaz, pytest) |
| 5 | Sınav: koltuk atama, ızgara, `yanyana.csv` |
| 6 | Lehim, kutu, uzun çalışma testi, rapor |

Her faz sonunda derlenebilir durum, testler ve `git commit`.

---

## 11. Kodlama kuralları

1. Pinler yalnız `config.h`'de, `DEVRE_YAPISI.md` §3 ile birebir.
2. `lib/kurallar` ve `lib/oturma`'ya `Arduino.h` eklenmez; kural değişince test güncellenir.
3. Okutma akışında `delay()` yok.
4. Dosyalara yalnız `loop()` yazar; web istekleri komut bırakır.
5. **Yorumlar Türkçe**; her önemli fonksiyonun başında ne yaptığını anlatan 1–3 satır. Dosya adları İngilizce/Türkçe kısa, tanımlayıcılar Türkçe ve tutarlı.
6. Kullanıcıya görünen metinler Türkçe ve doğru harflerle.
7. Kullanılan her kütüphane `docs/kaynaklar.md`'ye yazılır.

---

## 12. Sonra eklenebilecekler

Şu an tasarımda **olmayan** ve ileride eklenebilecek özellikler `EKLENECEK_SONRA.md`'dedir. Kullanıcı istemeden yazılmaz.
