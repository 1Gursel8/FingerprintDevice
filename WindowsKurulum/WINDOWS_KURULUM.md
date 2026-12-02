# Windows'ta kurulum ve kullanım

Bu kılavuz Windows'ta programın karta nasıl yükleneceğini, parçaların nasıl test edileceğini ve sitenin nasıl açılacağını
anlatır. Komutlar PowerShell içindir. Örneklerde proje `C:\proje\FingerprintDevice` klasöründedir.

## 1. Güvenlik ve kayıtlar

- Devreyi [Devre/DEVRE.md](../Devre/DEVRE.md) dosyasına göre kurun. Kablolara dokunmadan önce USB'yi çıkarın.
- Bütün modüller 3V3'ten beslenir. VIN'e modül bağlanmaz, DS3231 5 V'a bağlanmaz.
- Isınma, koku veya sürekli yeniden başlama olursa USB'yi hemen çıkarın.
- Normal yükleme ders dosyalarını ve parmak izlerini silmez. `erase` ve `uploadfs` komutları karttaki dosyaları, "Sensörü
  temizle" ise bütün parmak izlerini siler.

## 2. Bilgisayarı hazırlama

Kurulumları ve ilk derlemeyi internet varken yapın. `Yoklama-D1` ağına bağlanınca internet kesilir. Projenin yolu kısa,
boşluksuz ve Türkçe karaktersiz olmalı; OneDrive klasörü kullanmayın.

| Eksik araç | Kurulum |
|---|---|
| Git | `winget install --id Git.Git -e` |
| uv (Python'u da kurar) | `winget install --id astral-sh.uv -e` |
| PlatformIO | `uv tool install --python 3.13 --with pip platformio`, ardından `uv tool update-shell` |

Kurulumdan sonra yeni bir terminal açın. PlatformIO, VS Code eklentisiyle kurulduysa ve `pio` bulunamıyorsa komutlarda `pio`
yerine `& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe"` yazın.

Windows kullanıcı adında boşluk veya Türkçe karakter varsa ilk derlemeden önce şu komutu çalıştırıp yeni bir terminal açın:

```powershell
[Environment]::SetEnvironmentVariable("PLATFORMIO_CORE_DIR", "C:\.platformio", "User")
```

Projeyi indirip Python ortamını kurun:

```powershell
New-Item -ItemType Directory -Force C:\proje | Out-Null
Set-Location C:\proje
git clone https://github.com/1Gursel8/FingerprintDevice.git
Set-Location C:\proje\FingerprintDevice
uv venv --python 3.13 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
```

Ana programı ve parça testlerini derleyin:

```powershell
Set-Location C:\proje\FingerprintDevice\Kodlar\firmware
pio run -e esp32dev
pio run -e ornek_01_blink -e ornek_02_i2c_tarama -e ornek_03_oled -e ornek_04_rgb_led -e ornek_05_buzzer -e ornek_07_rtc -e ornek_08_as608
```

Devrede buton olmadığı için `ornek_06_butonlar` gerekmez.

## 3. Karta yükleme ve seri port

Kartı veri taşıyan bir USB kablosuyla bağlayın ve portu bulun:

```powershell
Set-Location C:\proje\FingerprintDevice
.venv\Scripts\python.exe WindowsKurulum\araclar\seri.py portlar
```

Aşağıdaki `COMx` yerine bulduğunuz portu yazın. Aygıt Yöneticisi'nde sarı ünlemli "CP2102" görünüyorsa Silicon Labs CP210x
sürücüsünü kurun.

**Yükleme**

1. Portu kullanan diğer programları kapatın.
2. BOOT düğmesini basılı tutun ve komutu çalıştırın. `ORTAM` yerine örneğin `esp32dev` yazın:

   ```powershell
   Set-Location C:\proje\FingerprintDevice\Kodlar\firmware
   pio run -e ORTAM -t upload --upload-port COMx
   ```

3. `SUCCESS` görününce BOOT'u bırakın ve EN düğmesine bir kez basın.

**Seri portu okuma**

```powershell
Set-Location C:\proje\FingerprintDevice
.venv\Scripts\python.exe WindowsKurulum\araclar\seri.py dinle --port COMx --sure 20 --reset
```

`--gonder "durum"` karta komut gönderir, `--bekle "metin"` o metin gelince dinlemeyi bitirir. Açılış yazıları görünmezse
dinleme sırasında EN'e bir kez basın. Komut gönderirken `--gecikme 5` eklemek, kartın açılmasını beklemek için yararlıdır.

## 4. Parça testleri

Her programı §3'teki gibi yükleyin ve sonucu kontrol edin.

| Program | Beklenen |
|---|---|
| `ornek_01_blink` | Karttaki LED yanıp söner |
| `ornek_02_i2c_tarama` | Her taramada `0x3C`, `0x57` ve `0x68` bulunur |
| `ornek_03_oled` | Türkçe harfler ve büyük "C4" görünür |
| `ornek_04_rgb_led` | Kırmızı, yeşil, mavi, sarı ve sönük mavi sırayla yanar |
| `ornek_05_buzzer` | İlk 3 saniye sessizdir, sonra bip desenleri duyulur |
| `ornek_07_rtc` | Saat her saniye ilerler. `--gonder "2026-12-04 13:00"` saati ayarlar |
| `ornek_08_as608` | `AS608 bulundu` ve `kapasite=150` görünür |

Sensörde kayıt ve arama da denenebilir. Önce `kayitli sablon=` sayısına bakın. Sayı 140'tan büyükse denemeyin, çünkü 149 dolu
olabilir. Daha önce kaydedilmemiş bir parmak kullanın:

- `--gonder "k 149"`: aynı parmağı iki kez okutup 149 numaraya kaydeder.
- `--gonder "a"`: okutulan parmağı arar.
- `--gonder "s 149"`: deneme kaydını siler. Bitince bu komutu mutlaka çalıştırın.

**Küçük numaralar gerçek öğrencilere ait olabilir. Örneğin `k 1`, 1 numaradaki kaydın üzerine yazar.**

## 5. Ana program

`esp32dev` ortamını yükleyin. Seri portta şu satır görünmelidir:

```
Wi-Fi: Yoklama-D1  ->  http://192.168.4.1/api/durum
```

`RTC BULUNAMADI`, `OLED BULUNAMADI` veya `LittleFS ACILAMADI` görünmemelidir. `--gecikme 5 --gonder "durum"` komutunun
cevabında `sensor=1` ve `rtc=1` olmalıdır.

## 6. Siteyi açma

1. Windows'u `Yoklama-D1` ağına bağlayın. Şifre `Kodlar\firmware\src\config.h` dosyasındaki `WIFI_SIFRE` değeridir. "İnternet
   yok" uyarısı normaldir.
2. Tarayıcıda `http://192.168.4.1/api/durum` adresini açın. JSON metni görünmelidir.
3. Siteyi başlatın:

   ```powershell
   Set-Location C:\proje\FingerprintDevice
   $env:CIHAZ_ADRES = "http://192.168.4.1"
   .venv\Scripts\python.exe -m streamlit run Kodlar\site\app.py
   ```

4. Tarayıcıda `http://localhost:8501` açılır. Cihazın saati yanlışsa **Saati eşitle**'ye basın. Siteyi kapatmak için terminalde
   Ctrl+C'ye basın.

## 7. Sistemi deneme

### 7.1 Liste ve parmak kaydı

1. **Dersler** sayfasında cihazda olmayan bir kodla (ör. `TEST10`) `ornek_excel\ogrenci_listesi_10.xlsx` dosyasını yükleyin.
2. **Kayıt Modu**'nda her öğrenci için farklı bir parmak kaydedin. İstemediğiniz öğrencileri atlayın.
3. Başka bir kodla (ör. `TEST5`) `ogrenci_listesi_5.xlsx` dosyasını yükleyin. İlk listede parmağı kaydedilen ortak öğrenciler
   yeniden okutmadan kayıtlı görünmelidir.

### 7.2 Yoklama

`saat_ilerlet.py`, dersin bitmesini beklememek için cihazın saatini ileri alır. **Yalnız test dersinde kullanın.** Site açıkken
ikinci bir PowerShell penceresinde çalıştırın:

```powershell
Set-Location C:\proje\FingerprintDevice
.venv\Scripts\python.exe WindowsKurulum\araclar\saat_ilerlet.py 22
```

A, B, C ve D, `TEST10` dersinde parmağı kayıtlı dört öğrencidir. Adımları arada uzun süre beklemeden uygulayın.

**Deneme 1: 50 dakikalık ders**

| # | Yapılacak | Beklenen |
|---|---|---|
| 1 | Önerilen başlangıç saatini kullanın. Çıkış saatini önce 40 dk, sonra 50 dk sonrasına ayarlayın | 40 dk'da düğme pasif, 50 dk'da ders başlar |
| 2 | A ve B okutsun | İkisi de **Geldi** |
| 3 | `saat_ilerlet.py 22`, sonra C okutsun | **Geç geldi** |
| 4 | `saat_ilerlet.py 20`, sonra A, C ve D okutsun; B okutmasın | A ve C **Çıkış alındı**, D **Yalnız çıkış** |
| 5 | `saat_ilerlet.py 30` | Oturum kendiliğinden kapanır |
| 6 | Son yoklama tablosuna bakın | A **0**, B, C ve D **0,5**, hiç okutmayanlar **1** |
| 7 | `saat_ilerlet.py --esitle` | Saat bilgisayarın saatine döner |

**Deneme 2: erken bitirme.** Farklı bir başlangıç saati seçin (en çok 10 dk sonrası). Çıkış saatini 90 dk sonrasına ayarlayın.

| # | Yapılacak | Beklenen |
|---|---|---|
| 1 | Yoklamayı başlatın, A okutsun | **Geldi** |
| 2 | "Dersi erken bitir" bölümünü açın | Düğme pasif, kalan süre görünür |
| 3 | `saat_ilerlet.py 42` | Onay kutusu kullanılabilir |
| 4 | Kutuyu işaretleyip **Dersi erken bitir**'e basın | Çıkış okutması 15 dk için açılır |
| 5 | A okutsun, sonra `saat_ilerlet.py 12` | **Çıkış alındı**, oturum hâlâ açık |
| 6 | `saat_ilerlet.py 4` | Oturum kapanır, A'nın devamsızlığı 0 |
| 7 | `saat_ilerlet.py --esitle` | Saat düzelir |

Saati yalnız oturum kapandıktan sonra eşitleyin. Sonraki ders, önceki oturum kapanınca başlatılabilir.

### 7.3 Diğer denemeler

- **Sınav:** Salon boyutunu girip parmak okutun. Cihazda ve sitede aynı koltuk görünmelidir.
- **İndirme:** Yoklama tablosunu Excel olarak indirin. Dosyada `cikis_saati` sütunu olmalıdır.
- **Kesinti:** Açık ders varken EN'e basın. Oturum ve okutmalar korunmalıdır.

## 8. Sorun giderme

Kablo değiştirmeden önce USB'yi çıkarın. Her seferinde tek bir şeyi değiştirip testi tekrarlayın.

| Belirti | Bakılacak yer |
|---|---|
| I²C'de hiç cihaz yok | SDA D21'de, SCL D22'de mi; 3V3 ve GND bağlı mı |
| Yalnız `0x3C` yok | OLED'in GND ve VCC sırası, SDA ve SCL kabloları |
| `0x57` ve `0x68` yok | DS3231'in VCC, GND, SDA ve SCL kabloları; modülün 6 pinli tarafı |
| LED'in bir rengi yanmıyor veya renkler karışık | O rengin kablosu ve direnci, LED'in bacak sırası |
| LED hiç yanmıyor | Katot, 220 Ω direnç ve GND bağlantısı |
| Buzzer ötmüyor | VCC, GND ve D13 |
| `AS608 CEVAP VERMIYOR` | TX → D16, RX → D17, 1 kΩ direnç, V+ ve GND. Kablo rengine değil pin yazısına bakın |
| `POWERON_RESET` tekrarlıyor | 3V3, GND veya EN'de gevşek temas |
| `Brownout` | Daha kısa ve kaliteli USB kablosu, bilgisayarın başka bir USB girişi |
| `Failed to connect` | BOOT basılı mı? Olmazsa USB'yi çıkarıp TX0, RX0, EN, D12, D2 ve D15'e bir şey değip değmediğine bakın |
| `waiting for download` | BOOT'u bırakıp EN'e basın |
| `Access is denied` | Portu kullanan başka bir program açık |
| PowerShell'de `>>` görünüyor | Komut eksik yapıştırılmış. Ctrl+C'ye basıp yeniden yapıştırın |
| Derlemede yol bulunamadı hatası | Yolda Türkçe karakter veya boşluk olabilir (§2) |

`Testler/adim*.py`, `Testler/eklenenler_donanim_v1.py` ve `dokuman_olustur.py` macOS'ta hazırlandı, Windows'ta denenmedi.
