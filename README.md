# Parmak İzi Tabanlı Akıllı Yoklama ve Sınav Oturma Düzeni Sistemi

**Hazırlayanlar:** Gürsel Uyanık, Enes İpek

ESP32 ve parmak izi sensörüyle ders yoklaması alan, sınavda öğrencilere koltuk veren bir sistemdir. Öğretim elemanı dersi veya
sınavı bilgisayardaki siteden başlatır, okutmaları canlı izler, sonuçları Excel veya CSV olarak indirir. Bilgisayar, cihazın
açtığı Wi-Fi ağına bağlanır; internet gerekmez.

![Breadboard üzerindeki devre](Devre/devre_fotografi.jpg)

## Özellikler

- **Parmak kaydı:** Öğrenci listesi Excel'den yüklenir. Parmağı bir derste kayıtlı olan öğrenci diğer derslerde de tanınır.
- **Ders yoklaması:** Öğrenciler girişte ve çıkışta parmak okutur. Sistem geç kalmaya ve çıkış durumuna göre devamsızlığı
  hesaplar. Ders, 30. dakikadan itibaren erken bitirilebilir.
- **Sınav:** Öğrenci parmağını okutunca koltuğu ekranda görünür. Önceki sınavlarda yan yana veya arka arkaya oturanlar
  yeniden komşu yapılmamaya çalışılır.
- **Geri bildirim:** Her okutmada OLED ekran, RGB LED ve gerektiğinde buzzer ile yanıt verilir.
- **Kesinti:** Açık oturum dosyada tutulur, kart yeniden açılınca devam eder.

Bütün kurallar: [Planlama/KARARLAR.md](Planlama/KARARLAR.md)

## Devre

ESP32 DevKit V1, DY50 parmak izi sensörü (AS608 ailesi), SSD1306 OLED, DS3231 saat modülü, RGB LED ve aktif buzzer
kullanıldı. Bütün modüller 3V3 hattından beslenir.

![Devre şeması](Devre/devre_semasi.png)

Pin tablosu, güvenlik kuralları ve gerçek devre testleri: [Devre/DEVRE.md](Devre/DEVRE.md)

## Klasörler

| Klasör | İçerik |
|---|---|
| [Kodlar/firmware](Kodlar/firmware) | ESP32 programı (PlatformIO), parça test programları (`examples`) ve sanal cihaz |
| [Kodlar/site](Kodlar/site) | Streamlit sitesi |
| [Kodlar/dokuman](Kodlar/dokuman) | [Sistem ve kod dokümanı (PDF)](Kodlar/dokuman/Sistem_ve_Kod_Dokumani.pdf) |
| [Devre](Devre) | Devre şeması, fotoğraf, bağlantılar ve devre testleri |
| [Planlama](Planlama) | Teknik kararlar ve sistemin kuralları |
| [Testler](Testler) | C++ ve Python testleri, simülasyonlar; sonuçlar `Çıktılar` klasöründe |
| [WindowsKurulum](WindowsKurulum) | [Windows kılavuzu](WindowsKurulum/WINDOWS_KURULUM.md), yardımcı araçlar ve örnek Excel dosyaları |

## Kurulum

| Gerekli | Ne için |
|---|---|
| Python 3.11 veya üstü (3.13 ile denendi) | Site, testler ve raporlar |
| PlatformIO Core 6 (`pio`) | ESP32 programı ve sanal cihaz |
| C++ derleyici (macOS: `xcode-select --install`, Windows: MinGW-w64, Linux: g++) | Yalnız sanal cihaz ve C++ testleri |
| Google Chrome | Yalnız ekran görüntüsü alan rapor betikleri (isteğe bağlı) |

PlatformIO, macOS'ta `brew install platformio`, diğer sistemlerde `pip install platformio` ile kurulabilir. ESP32 kütüphaneleri
ilk derlemede indirilir. Windows için ayrıntılı adımlar: [WINDOWS_KURULUM.md](WindowsKurulum/WINDOWS_KURULUM.md)

```bash
git clone https://github.com/1Gursel8/FingerprintDevice.git
cd FingerprintDevice
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt          # Windows: .venv\Scripts\pip install -r requirements.txt
```

## Gerçek cihazla çalıştırma

1. Devreyi [Devre/DEVRE.md](Devre/DEVRE.md) §1'e göre kurun.
2. ESP32'yi USB ile bağlayın. Port görünmezse kartın USB çipine uygun sürücüyü kurun (CP2102 için Silicon Labs, CH340 için WCH).
3. Programı yükleyin. "Connecting..." yazısında beklerse BOOT düğmesini basılı tutun:

   ```bash
   cd Kodlar/firmware
   pio run -e esp32dev -t upload
   ```

4. Bilgisayarı `Yoklama-D1` ağına bağlayın. Şifre `Kodlar/firmware/src/config.h` dosyasındaki `WIFI_SIFRE` değeridir.
   macOS "Yerel Ağ" izni isterse onaylayın.
5. Proje klasörüne dönün ve siteyi açın:

   ```bash
   cd ../..
   .venv/bin/streamlit run Kodlar/site/app.py         # Windows: .venv\Scripts\streamlit run Kodlar\site\app.py
   ```

6. Yan paneldeki cihaz adresini `http://192.168.4.1` yapın. Saat yanlışsa **Saati eşitle**'ye basın.
7. **Dersler** sayfasından listeyi yükleyin, **Kayıt Modu** ile parmakları kaydedin, sonra yoklama veya sınav başlatın.

Normal yükleme, karttaki ders dosyalarını ve sensördeki parmak izlerini silmez.

## Donanım olmadan deneme

Sanal cihaz, ESP32'deki iş mantığını bilgisayarda çalıştırır. İki terminali de proje klasöründe açın.

```bash
# 1. terminal: sanal cihaz (hazır dersler ve 40 sentetik öğrenci)
pio run -d Kodlar/firmware -e sim
Kodlar/firmware/.pio/build/sim/program --hazir Testler/veri/sentetik_ogrenciler.csv

# 2. terminal: site
.venv/bin/streamlit run Kodlar/site/app.py
```

Site `http://localhost:8501` adresinde açılır. Cihaz adresi `http://127.0.0.1:8080` olmalıdır. Yan paneldeki "Sanal cihaz"
bölümünden parmak okutabilir ve saati ileri alabilirsiniz. Bu komutlar macOS ve Linux içindir. Sanal cihaz Windows'ta denenmedi.

## Testler

```bash
pio test -d Kodlar/firmware -e native               # C++ testleri
pio run -d Kodlar/firmware -e sim                   # önceki komut sanal cihazın derlemesini siler
.venv/bin/python -m pytest Testler/python -v        # site ve haberleşme testleri
```

`Testler/adim0` ile `adim9` arasındaki betikler, modüllerin test ve simülasyon raporlarını üretir.
`eklenenler_donanim_v1.py` son yoklama kurallarını sınar. Raporlar `Testler/Çıktılar/` klasöründedir. Simülasyonlar sabit
tohumla çalışır ve yalnız sentetik öğrenci bilgileri kullanılır.
