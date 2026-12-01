# Parmak İzi Yoklama ve Sınav Oturma Sistemi

ESP32 + AS608 parmak izi sensörüyle ders yoklaması ve kurallı sınav oturma düzeni. Hoca, bilgisayarda çalışan
Streamlit sitesinden dersi/sınavı başlatır, okutmaları canlı izler, sonuçları CSV/Excel olarak indirir.
Donanım olmadan da her şey **sanal cihazla** (bilgisayarda çalışan ESP32 taklidi) denenebilir.

> **Windows + gerçek devre:** [WindowsKurulum/WINDOWS_KURULUM.md](WindowsKurulum/WINDOWS_KURULUM.md)
> (Claude Code için yazılacak mesaj: [CLAUDE_CODE_PROMPT.txt](WindowsKurulum/CLAUDE_CODE_PROMPT.txt))

## Gerekenler

| Araç | Sürüm | Ne için |
|---|---|---|
| Python | 3.11 veya üstü (3.13 ile denendi) | Site, testler, raporlar |
| PlatformIO Core (`pio`) | 6.x | Sanal cihazı ve ESP32 yazılımını derlemek |
| C++ derleyici | macOS: Xcode Command Line Tools (`xcode-select --install`) · Windows: MinGW-w64 g++ (MSYS2/WinLibs, PATH'te; denenmedi) · Linux: g++ | Yalnız sanal cihaz ve testler (karta yüklemek için gerekmez) |
| Google Chrome | — | Yalnız ekran görüntüsü alan rapor betikleri için (isteğe bağlı) |

PlatformIO kurulumu: macOS'ta `brew install platformio`, diğer sistemlerde `pip install platformio`.
ESP32 kütüphaneleri ilk derlemede otomatik indirilir.

## Kurulum (bir kez)

```bash
git clone https://github.com/1Gursel8/FingerprintDevice.git
cd FingerprintDevice
git checkout DonanımV1

python3 -m venv .venv
.venv/bin/pip install -r requirements.txt          # Windows: .venv\Scripts\pip install -r requirements.txt
```

## Siteyi çalıştırma (sanal cihazla, donanımsız)

İki ayrı terminal açın, ikisinde de proje klasöründe olun.

**1. terminal — sanal cihaz** (dersler ve 40 öğrencinin parmağı hazır yüklenir):
```bash
cd Kodlar/firmware
pio run -e sim
.pio/build/sim/program --hazir ../../Testler/veri/sentetik_ogrenciler.csv
```
`Sanal cihaz hazır: http://127.0.0.1:8080` yazısı görünmeli. Saat bilgisayarın saatidir; isterseniz
`--saat "2026-12-04 12:50"` ile değiştirilebilir.

**2. terminal — site:**
```bash
.venv/bin/streamlit run Kodlar/site/app.py
```
Tarayıcıda **http://localhost:8501** açılır. Yan paneldeki cihaz adresi `http://127.0.0.1:8080` olmalıdır.

**Sitede deneme:** yan paneldeki "🧪 Sanal cihaz" bölümünden öğrenci seçip **Parmağı okut**, zamanı ileri almak için
**+1 / +5 / +15 dk**. Sayfalar: Genel bakış · Dersler · Kayıt Modu · Ders Yoklama · Sınav · Dosyalar ve raporlar.
Bir sayfayı doğrudan açmak için: `http://localhost:8501/?sayfa=Sınav`.

Kapatmak için iki terminalde de `Ctrl+C`.

## Öğrenci listesi (Excel) ve çıkış okutması

- **Dersler** sayfasından `.xlsx` (Numara, Ad, Soyad) ya da CSV yüklenir. Örnekler `WindowsKurulum/ornek_excel/`:
  10 kişilik liste ve bu 10 kişinin içinden 5 kişilik liste. Ortak öğrencinin parmağı bir kez kaydedilir.
- Derse **başlangıç ve çıkış saati** girilir; arası en az 50 dk olmalıdır. 30. dakikada giriş kapanır. **Çıkış okutması** ders bitiminden 15 dk önce → 10 dk sonra arasındadır;
  okutmayan Geldi → 0,5, Geç geldi → 1 devamsızlık alır. Oturum bitişten 10 dk sonra kendiliğinden kapanır.
- Girişi olmayıp **yalnız çıkış** okutan 0,5 devamsızlık alır.
- **Dersi erken bitir**, 30. dakikadan (giriş kapanınca) itibaren kullanılabilir. Çıkış okutması hemen açılır, 15 dk açık
  kalır, sonra oturum kapanır.

## Gerçek ESP32 ile bağlantı

- Devreyi `yeniKonusma/DEVRE_YAPISI.md` §3'teki pinlere göre kurun; **tüm modüller 3V3'ten** beslenir (5 V yok).
- ESP32'yi USB ile takın; port görünmeli (`ls /dev/cu.*`). Görünmezse USB çipine göre sürücü: CP2102 → Silicon Labs,
  CH340/CH9102 → WCH. Kablonun veri kablosu olduğundan emin olun.
- İsterseniz önce modülleri tek tek deneyin: `pio run -e ornek_02_i2c_tarama -t upload` … (`examples/01–08`,
  ayrıntı `Planlama/DONANIM_ICIN.md`).
- Sensörün T-OUT pini kullanılmaz (`config.h`: `FP_TOUCH_VAR 0`); parmak doğrudan görüntü denemesiyle algılanır.
- Yazılımı yükleyin (seri monitör kapalıyken): `cd Kodlar/firmware && pio run -e esp32dev -t upload`.
  Dosya sistemi ilk açılışta kendiliğinden hazırlanır; ayrıca `uploadfs` gerekmez.
- Seri monitör: `pio device monitor` → açılışta `Wi-Fi: Yoklama-D1 -> http://192.168.4.1/api/durum` görünmeli.
- Bilgisayarı **`Yoklama-D1`** Wi-Fi ağına bağlayın (şifre `config.h` içindeki `WIFI_SIFRE`, şu an `yoklama123`).
  Bu ağdayken bilgisayar internete çıkamaz; bu normaldir.
- macOS "Yerel Ağ" izni sorarsa **İzin ver** (yanlışlıkla reddedilirse: Ayarlar → Gizlilik ve Güvenlik → Yerel Ağ).
- Siteyi açın (`.venv/bin/streamlit run Kodlar/site/app.py`), yan paneldeki adresi **`http://192.168.4.1`** yapın.
  Sanal cihazı çalıştırmanıza gerek yoktur.
- Yan panelden **Saati eşitle** (saat eşitlenmeden yoklama/sınav başlatılamaz).
- **Dersler** sayfasından ders + öğrenci listesi ekleyin → **Kayıt Modu** ile parmakları kaydedin → yoklama/sınav.
- Sensörsüz denemek için: `pio run -e esp32_sahte -t upload`; seri monitörden `parmak <n>` / `kaldir`.

## Testler

```bash
cd Kodlar/firmware && pio test -e native        # C++ birim testleri
pio run -e sim                                  # (pio test sanal cihaz derlemesini siler)
cd ../.. && .venv/bin/python -m pytest Testler/python -v   # haberleşme + site testleri
```

## Belgeler

- Sistem ve kod yapısı: `Kodlar/dokuman/Sistem_ve_Kod_Dokumani.pdf`
- Kararlar ve kurallar: `Planlama/KARARLAR.md` · son durum: `Planlama/DURUM.md`
- Test raporları ve görseller: `Testler/Çıktılar/<adım>/RAPOR.md` · sürüm eklemeleri: `Testler/Çıktılar/Eklenenler/`
- `yeniKonusma/` eski plandır (yalnız `DEVRE_YAPISI.md` donanım için geçerli).
