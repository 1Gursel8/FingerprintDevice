# Parmak İzi Yoklama ve Sınav Oturma Sistemi

ESP32 + AS608 parmak izi sensörüyle ders yoklaması ve kurallı sınav oturma düzeni. Hoca, bilgisayarda çalışan
Streamlit sitesinden dersi/sınavı başlatır, okutmaları canlı izler, sonuçları CSV/Excel olarak indirir.
Donanım olmadan da her şey **sanal cihazla** (bilgisayarda çalışan ESP32 taklidi) denenebilir.

## Gerekenler

| Araç | Sürüm | Ne için |
|---|---|---|
| Python | 3.11 veya üstü (3.13 ile denendi) | Site, testler, raporlar |
| PlatformIO Core (`pio`) | 6.x | Sanal cihazı ve ESP32 yazılımını derlemek |
| C++ derleyici | macOS: Xcode Command Line Tools (`xcode-select --install`) · Windows: MSYS2 g++ · Linux: g++ | Sanal cihaz ve birim testleri |
| Google Chrome | — | Yalnız ekran görüntüsü alan rapor betikleri için (isteğe bağlı) |

PlatformIO kurulumu: macOS'ta `brew install platformio`, diğer sistemlerde `pip install platformio`.
ESP32 kütüphaneleri ilk derlemede otomatik indirilir.

## Kurulum (bir kez)

```bash
git clone https://github.com/1Gursel8/FingerprintDevice.git
cd FingerprintDevice
git checkout donanımsızV3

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
