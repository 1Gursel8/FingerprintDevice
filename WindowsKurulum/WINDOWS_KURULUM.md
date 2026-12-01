# Windows'ta kurulum ve devre kontrolü

Bu belge, projenin Windows PC'sinde çalışan **Claude Code** içindir. Devre kurulu durumda. Senin işin:

1. Bilgisayarı hazırlamak ve programı derlemek.
2. Karta yükleme yapmak, **her parçayı tek tek test etmek** ve devrede sorun olup olmadığını bulmak.
3. DonanımV1 ana programını karta yükleyip USB üzerinden doğrulamak.
4. Sonuçları `WindowsKurulum/KONTROL_RAPORU.md` dosyasına yazıp **durmak**.

Wi-Fi bağlantısını ve Wi-Fi testlerini **kullanıcı kendisi yapacak** (§10). Kullanıcı eklemelere bundan sonra geçecek.

> DonanımV1, gerçek kartta ve Windows'ta **henüz hiç çalıştırılmadı**. Mac'te sanal cihazla test edildi, ESP32 için derlendi.
> Önceki donanım testleri (30.11.2026) eski sürümle yapıldı. Devre o zaman çalışıyordu, ama taşınırken kablo oynamış olabilir.

---

## 1. Çalışma kuralları

**İş bölümü**

| Claude Code yapar | Kullanıcı yapar |
|---|---|
| Kurulum, derleme, yükleme komutları, seri port okuma, sonuçları yorumlama | USB takıp çıkarma, kablolar, BOOT / EN düğmeleri, parmak okutma |
| Raporu yazma | LED, ses ve ekranda **ne gördüğünü** söyleme |

- Fiziksel işleri **tek tek** iste ve kullanıcının cevabını bekle. Görmediğin sonucu (LED rengi, ses, ekran) uydurma, soru sor.
- Seri porttan anlaşılamayan şeyi "doğrulandı" diye yazma. Kablonun doğru delikte olduğunu yazılım göremez.
- Bir test kalırsa **sonrakine geçme**. Önce §8'e bak, düzelt, aynı testi yinele.
- Kullanıcı istemeden kod ya da pin değiştirme, özellik ekleme, commit ve push yapma.
- Yeniden kablolama gerekiyorsa önce **USB çıkarılır**, sonra değişiklik yapılır. Bu kuralın istisnası yok.

**Veriyi koru.** Kartta ders listeleri, sensörde kayıtlı parmaklar olabilir. Kullanıcı açıkça istemeden şunları **çalıştırma**:

- `pio run -t erase`, `-t uploadfs` ve `erase_flash`
- `sensor_temizle`, `ders_sil` ve `ogrenci_sil` komutları
- `ornek_08` içinde `k 1` gibi küçük numaralar. Gerçek bir öğrencinin parmak izinin üzerine yazar; yalnız `149` kullan (§6, test 7).

Normal `-t upload` yalnız programı değiştirir. Ders dosyaları ve parmak izleri kalır.

**Hangi belge geçerli?** Sırasıyla bu dosya, `Planlama/KARARLAR.md` ve `yeniKonusma/DEVRE_YAPISI.md` (yalnız pinler ve güvenlik).
`yeniKonusma/CLAUDE.md` ve o klasördeki diğer iş kuralları **geçersizdir**. O dosya otomatik yüklense bile "karta kendin yükleme
yapma" gibi kurallarına uyma. Breadboard için bu dosyanın §3'ü esastır; `DEVRE.png` ve DEVRE_YAPISI §6.1 eski yerleşimi gösterir.

---

## 2. Güvenlik

- Bütün modüller **3V3** ile beslenir, 5 V kullanılmaz. **VIN pinine hiçbir şey takılmaz.**
- **RTC modülüne pil takılmaz.** R4 direnci (üzerinde "201" yazar) sökülmedi, pili şarj etmeye çalışır.
- OLED'in pin sırası **GND – VCC – SCL – SDA**. GND ile VCC ters takılırsa ekran yanar.
- Sensörde kablo **rengine** güvenilmez, pinin etiketi okunur.
- ESP32 masada duruyor. Altında metal olmamalı, tercihen kartona bantlanır. Şu boş pinler bantla yalıtılır:
  **VIN, EN, TX0, RX0, D12, D2, D15**. Yan yana dişi uçların metalleri birbirine değmemeli (özellikle GND–3V3 ve GND–VIN).
- Parça ısınırsa, koku gelirse ya da kart sürekli yeniden başlarsa **USB hemen çıkarılır**.
- Test sırasında karta ve kablolara dokunulmaz.

---

## 3. Devre: olması gereken bağlantılar

Parçalar: ESP32 DevKit V1 (30 pin, CP2102), DY50 parmak izi sensörü (AS608 ailesi), SSD1306 OLED, DS3231 RTC (HW-084),
ortak katot RGB LED, aktif buzzer modülü, tek 830'luk breadboard. **Buton yok** (D14 ve D33 boş).

**Raylar**

| Ray | Bağlı olanlar |
|---|---|
| Sol kırmızı = **3V3** | ESP32 3V3 · sensör V+ · sensör T-3V3 · OLED VCC · RTC VCC · buzzer VCC |
| Sol mavi = **GND** | ESP32 GND · sensör, OLED, RTC ve buzzer GND · sağ mavi raya köprü |
| Sağ mavi = **GND** | LED katodu |
| Sağ kırmızı | Boş, bantlı |

**ESP32 → breadboard** (toplam 11 kablo: 9 sinyal + 3V3 + GND). Kartın **üzerindeki yazı** esastır.

| ESP32 | Delik | Aynı satırdaki diğer bağlantılar | Görev |
|---|---|---|---|
| D21 | 1a | 1c = OLED SDA, 1d = RTC SDA | I²C SDA (**D19 değil**) |
| D22 | 5a | 5c = OLED SCL, 5d = RTC SCL | I²C SCL |
| RX2 (16) | 10a | 10c = sensör **TX** | Sensörden gelen veri |
| TX2 (17) | 15a | 15e–15f = **1 kΩ**, 15h = sensör **RX** | Sensöre giden veri |
| D27 | 20a | 20c = sensör T-OUT | Dokunma çıkışı (ana program kullanmaz) |
| D13 | 25a | 25c = buzzer I/O | Buzzer |
| D25 | 30a | 30e–30f = **220 Ω**, 30h = LED kırmızı | |
| D26 | 32a | 32e–32f = **100 Ω**, 32h = LED yeşil | |
| D32 | 33a | 33e–33f = **100 Ω**, 33h = LED mavi | |
| 3V3 | Sol kırmızı ray | | |
| GND | Sol mavi ray | | |

- LED'in **en uzun bacağı (katot)** 31h'de, 31j'den sağ mavi raya (GND) kablo gider. Bacak sırası çoğunlukla
  Kırmızı – Katot – Yeşil – Mavi.
- Dirençler orta oluğun üzerinden, e ile f arasında durur.
- RTC'nin 6 pinli tarafı kullanılır. 32K, SQW ve karşı kenardaki 4 delik boştur. Sensörde U+ / U− varsa boştur.

ESP32'de **boş kalan** pinler: VP, VN, D34, D35, D33, D14, D12, D23, D19, D18, D5, D4, D2, D15, TX0, RX0, EN, VIN
ve sol taraftaki GND.

---

## 4. Bilgisayarı hazırlama

Komutlar **PowerShell** içindir. Başka bir kabukta çalışıyorsan uyarla. Bütün kurulumları ve §4.4'teki derlemeleri
**internet varken** bitir; `Yoklama-D1` ağına bağlanınca internet gider.

### 4.1 Araçlar

Önce ne kurulu, ona bak:

```powershell
git --version
uv --version
pio --version
Test-Path "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe"
```

Yalnız eksik olanları kur:

| Eksik | Kurulum |
|---|---|
| git | `winget install --id Git.Git -e` |
| uv (Python'u da kurar) | `winget install --id astral-sh.uv -e` |
| PlatformIO | VS Code "PlatformIO IDE" eklentisi kuruluysa kendi `pio.exe`'sini kullan. Yoksa: `uv tool install --python 3.13 --with pip platformio`, ardından `uv tool update-shell` |

Yeni kurulan araç bulunamıyorsa terminali (gerekirse VS Code'u) kapatıp aç. `pio` tanınmıyor ama yukarıdaki `Test-Path`
`True` verdiyse komutlarda `pio` yerine şunu yaz: `& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe"`

Windows kullanıcı adında Türkçe karakter ya da boşluk varsa PlatformIO için düz bir klasör seç. Bunu araç paketlerini
indirmeden önce yap ve sonra **yeni bir terminal aç**:

```powershell
[Environment]::SetEnvironmentVariable("PLATFORMIO_CORE_DIR", "C:\.platformio", "User")
```

VS Code eklentisinin `pio.exe`'si bu ayardan önce kurulduysa yine eski klasördedir. Önce o yolu dene.

### 4.2 Proje

Klasör yolu kısa, boşluksuz ve Türkçe karaktersiz olsun. OneDrive içinde olmasın. Depo **özeldir**: ilk indirmede tarayıcıdan
GitHub girişi istenir ve girişi kullanıcı yapar. Şifre ya da token isteme, hiçbir yere yazma.

```powershell
New-Item -ItemType Directory -Force C:\proje | Out-Null
Set-Location C:\proje
git clone -b "DonanımV1" https://github.com/1Gursel8/FingerprintDevice.git
Set-Location C:\proje\FingerprintDevice
git branch --show-current
git status --short
```

Beklenen: dal `DonanımV1`, `git status` boş. Proje zaten indirildiyse yeniden indirme, bulunduğu klasörü kullan; başka
daldaysa (ör. `DonanımsızV4`) önce `git status`'a bak, sonra `git fetch origin` ve `git switch DonanımV1` ile geç. Dal
değişince **karta yeniden yükle** (§7): kurallar kartta çalışır. Dal adı
terminalde bozuk çıkarsa `git branch -r` listesindeki `Donan…mV1` dalına geç. Proje başka klasördeyse aşağıdaki
`C:\proje\FingerprintDevice` yollarını değiştir.

### 4.3 Python

```powershell
Set-Location C:\proje\FingerprintDevice
uv venv --python 3.13 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
.venv\Scripts\python.exe -c "import streamlit, openpyxl, serial; print('tamam')"
```

`.venv` içinde `Scripts` yerine `bin` oluştuysa Python standart dışıdır. `uv python install 3.13` komutunu çalıştır,
`uv venv --clear --managed-python --python 3.13 .venv` ile ortamı yeniden oluştur ve paketleri tekrar kur.
Ortamı etkinleştirmek (`Activate.ps1`) gerekmez.

### 4.4 Derleme (kart takılı değilken)

```powershell
Set-Location C:\proje\FingerprintDevice\Kodlar\firmware
pio run -e esp32dev
pio run -e ornek_01_blink -e ornek_02_i2c_tarama -e ornek_03_oled -e ornek_04_rgb_led -e ornek_05_buzzer -e ornek_07_rtc -e ornek_08_as608
```

Hepsi `SUCCESS` olmalı. İlk derleme ESP32 araçlarını indirdiği için uzun sürebilir. Zaman aşımına uğramaması için arka planda
çalıştır. `ornek_06_butonlar` derlenmez, çünkü devrede buton yok.

**İsteğe bağlı (karta yüklemek için gerekmez):** sanal cihaz, `pio test -e native` ve `pytest` için PATH'te MinGW-w64 `g++`
gerekir. Sanal cihaz Windows için yalnız Mac'te çapraz derlendi, burada ilk kez çalışacak. `Testler/adim*.py`,
`eklenenler*.py` ve `dokuman_olustur.py` Mac yollarına ve yazı tiplerine bağlıdır; Windows'ta çalıştırma.

---

## 5. Enerji vermeden önce ve karta bağlanma

### 5.1 Gözle kontrol (USB takılı DEĞİLKEN)

Kullanıcıdan §3'ü şu sırayla, tek tek doğrulamasını iste:

1. USB çıkarılmış. RTC'de pil yok. VIN boş.
2. 3V3 ve GND kabloları doğru raylarda. Sağ kırmızı ray boş. GND köprüsü takılı.
3. OLED: GND → mavi ray, VCC → kırmızı ray (**etiketten** okunur).
4. Sensör (etiketten): V+ ve T-3V3 → 3V3, GND → GND, TX → 10c, RX → 15h, T-OUT → 20c.
5. RTC ve buzzer: VCC → 3V3, GND → GND. Sinyal uçları §3'teki deliklerde.
6. Dokuz sinyal kablosu: **iki ucu da** §3'teki gibi (ESP32 yazısı ve satır numarası).
7. Boş tehlikeli pinler yalıtılmış, açıkta metal uç yok.
8. Multimetre varsa, **USB takılı değilken**: 3V3–GND ve VIN–GND arasında kısa devre yok. Sürekli ötüyorsa ya da ≈0 Ω ise
   **USB takılmaz**. Bip sesi kısa süreliyse kondansatör doluyor olabilir; ohm kademesinde tekrar ölçülür.

Multimetre yoksa rapora "kısa devre ölçümü yapılmadı" yaz.

### 5.2 Port ve sürücü

Kullanıcı USB'yi **veri taşıyan** bir kabloyla taksın. Kartın güç ışığı yanmalı, hiçbir parça ısınmamalı. Sonra:

```powershell
Set-Location C:\proje\FingerprintDevice
.venv\Scripts\python.exe WindowsKurulum\araclar\seri.py portlar
```

`<-- ESP32 olabilir (CP210x)` yazan satırdaki port kullanılır. Aşağıda **`COMx`** geçen yere onu yaz. (Önceki bilgisayarda
COM15'ti, burada farklı olabilir.) Birden fazla aday varsa kullanıcı USB'yi çıkarıp takarken listeyi karşılaştır.

Port yoksa başka bir kablo ve USB girişi denenir. Aygıt Yöneticisi'nde sarı ünlemli "CP2102" varsa kullanıcı, silabs.com'daki
"USB to UART Bridge VCP Drivers" sayfasından **CP210x Universal Windows Driver**'ı indirip kurar.

### 5.3 Kartın şu anki durumu (yüklemeden önce)

```powershell
.venv\Scripts\python.exe WindowsKurulum\araclar\seri.py dinle --port COMx --sure 25 --reset --gecikme 10 --gonder "durum" --gonder "GET /api/dersler"
```

Ana program yüklüyse `sablon=` sayısını ve ders listesini rapora yaz; **sonda bunlarla karşılaştıracağız** (§7).
Cevap gelmezse kartta bir test programı olabilir: "ilk durum okunamadı" yaz ve devam et.

### 5.4 Seri port aracı

`pio device monitor` etkileşimlidir ve senin için uygun değildir. Bunun yerine `seri.py` kullan. Araç portu RTS/DTR kapalı
açar, belirtilen süre dinler ve sonunda bir özet yazar.

| Seçenek | Anlamı |
|---|---|
| `--sure 20` | 20 sn dinler |
| `--reset` | Başta kartı yeniden başlatmayı dener. Açılış yazıları gelmezse komutu yinele ve kullanıcıdan dinleme sırasında **EN**'e bir kez basmasını iste |
| `--gonder "durum"` | Satır gönderir (birden çok olabilir). İlk komut 2 sn sonra gider, `--gecikme 5` ile değişir |
| `--bekle "metin"` | Metin gelince hemen biter |

Çıkış kodu: 0 tamam · 1 port açılamadı ya da bağlantı koptu · 2 beklenen metin gelmedi · 3 hiç veri yok.
Çıkış kodu 0 tek başına testin geçtiğini göstermez; **özetteki `SORUN:` satırlarını ve metni de oku**. `{...}` biçimindeki JSON
komutlarında PowerShell 5.1 tırnakları bozabilir. Bu kontrollerde onlara gerek yok.

Şu çıktılar önemsizdir: açılıştaki birkaç bozuk karakter ve ilk açılıştaki `/littlefs/oturum.json does not exist` hatası.

### 5.5 Karta yükleme (her yüklemede)

Bu kart yükleme moduna kendiliğinden girmiyor, **BOOT** düğmesi gerekiyor. Kullanıcı komutun çıktısını anlık göremeyebilir.
Bu yüzden şu sırayı izle:

1. Program derlenmiş olsun. Portu kullanan monitör ya da program açık olmasın.
2. Kullanıcıya şunu yaz: "**BOOT'u basılı tutun ve 'hazır' yazın. Ben 'bitti' diyene kadar bırakmayın.**" Cevabı bekle.
   Komut için izin penceresi çıkarsa kullanıcı onaylarken de BOOT'u bırakmaz.
3. Yüklemeyi çalıştır:

   ```powershell
   Set-Location C:\proje\FingerprintDevice\Kodlar\firmware
   pio run -e ORTAM -t upload --upload-port COMx
   ```

4. `SUCCESS` görünce "**Bitti: BOOT'u bırakın, sonra EN'e bir kez basın**" yaz ve cevabı bekle.
5. Sonraki `seri.py` komutundan önce `Set-Location C:\proje\FingerprintDevice` ile kök klasöre dön.

Yükleme olmazsa (`Failed to connect`, `Wrong boot mode`): BOOT'un gerçekten basılı olduğunu doğrula ve yeniden dene. BOOT
basılıyken EN'e bir kez basıp bırakmak da işe yarayabilir. İki denemede de olmazsa **USB'yi çıkart** ve TX0, RX0, EN, D12,
D2 ve D15'e bir şey değip değmediğine baktır. `Access is denied` hatası portun başka bir programda açık olduğunu gösterir.

---

## 6. Parça testleri (sırayla)

Her satırda §5.5 ile yükle, sonra kök klasörden seri portu dinle. Seri portta sonuç doğruysa kullanıcıya **ne gördüğünü**
sor. Cevabı rapora yaz, sonra devam et. Aşağıdaki `seri` kelimesi şu komutun kısaltmasıdır:
`.venv\Scripts\python.exe WindowsKurulum\araclar\seri.py dinle --port COMx`

| # | Ortam | Komut | Seri portta beklenen | Kullanıcıya sor |
|---|---|---|---|---|
| 1 | `ornek_01_blink` | `seri --sure 10` | `blink 0, 1, 2…` sayısı artar, reset olmaz | Karttaki mavi LED yanıp sönüyor mu? |
| 2 | `ornek_02_i2c_tarama` | `seri --sure 12` | `0x3C`, `0x57`, `0x68` ve `Toplam 3 cihaz`, **her taramada aynı** | — |
| 3 | `ornek_03_oled` | `seri --sure 8` | `OLED: Turkce metin ve 'C4' cizildi` | Ekranda `ÇĞİÖŞÜ çğıöşü`, "Ahmet Yılmaz GELDİ" ve büyük "C4" var mı, görüntü düzgün mü? |
| 4 | `ornek_07_rtc` | Aşağıda | Saat ayarlanır, her saniye artar | — |
| 5 | `ornek_04_rgb_led` | `seri --sure 12` | `kirmizi, yesil, mavi, sari, sonuk mavi, kapali` sırayla döner | Renkler bu sırada mı, hepsi yanıyor mu? |
| 6 | `ornek_05_buzzer` | `seri --sure 15 --reset` | `kisa bip`, `iki kisa bip`, `uzun bip` | EN'e basınca ilk 3 sn sessiz mi? Sonra sesler bu sırayla geliyor mu? |
| 7 | `ornek_08_as608` | Aşağıda | Sensör bulunur, kayıt ve arama çalışır | — |

Buton testi (`ornek_06`) **atlanır**. OLED takılı değilken de test 3'ün seri yazısı çıkar. Yani OLED, ancak 0x3C bulunduysa
**ve** kullanıcı görüntüyü doğruladıysa geçmiş sayılır.

### Test 4: RTC

```powershell
$simdi = Get-Date -Format "yyyy-MM-dd HH:mm"
.venv\Scripts\python.exe WindowsKurulum\araclar\seri.py dinle --port COMx --sure 15 --gecikme 5 --gonder "$simdi"
```

Beklenen: `Saat ayarlandi`, sonra saniye saniye artan doğru saat ve makul bir sıcaklık (oda sıcaklığına yakın).
`RTC bulunamadi!` çıkmamalı. Saat donuk, sıcaklık anlamsızsa bağlantı sorunludur. `RTC guc kaybetmis` yazısı pil olmadığı için **normaldir**.

### Test 7: Parmak izi sensörü

1. Bağlantı: `seri --sure 10 --reset --bekle "Komutlar:"`
   Beklenen: `AS608 bulundu, sifre dogru` ve `kapasite=150`. `kayitli sablon=` sayısını rapora yaz.
   **Kapasite 150 değilse ya da kayıtlı şablon 140'tan fazlaysa** adım 3–5'i yapma, kullanıcıya sor (149 boş olmayabilir).
2. T-OUT kablosu (parmak yok): `seri --sure 10 --gecikme 3 --gonder "t"` → `TOUCH=1`.
   Kullanıcı parmağını koyup tutarken aynı komut → `TOUCH=0`. Farklı çıkarsa T-OUT ve T-3V3 kablolarına bak.
   Ana program bu pini kullanmadığı için (`FP_TOUCH_VAR 0`) bu, rapora **uyarı** olarak yazılır ve teste devam edilir.
3. Kayıt: kullanıcı sistemde **kayıtlı olmayan** bir parmak seçsin. Komuttan önce adımları anlat: koy, 2 sn sonra kaldır,
   2 sn sonra **aynı parmağı** yeniden koy. Sonra:
   `seri --sure 45 --gecikme 5 --gonder "k 149" --bekle "storeModel(149)"`
   Beklenen: iki kez `image2Tz(...) = 0`, `createModel = 0` ve `storeModel(149) = 0`. `image2Tz` 0 değilse parmak iyi
   okunmamıştır: kart yeni komut beklediğinden emin olmak için EN'e bastır, sonra adımı yinele.
4. Arama: kullanıcı aynı parmağı koysun: `seri --sure 20 --gecikme 5 --gonder "a" --bekle "BULUNDU"`
   Beklenen: `BULUNDU: id=149 skor=…`. Başka bir numara çıkarsa o parmak zaten kayıtlıdır. **O kaydı silme**; adım 5'ten sonra
   başka bir parmakla 3–4'ü yinele. Ardından kayıtsız başka bir parmakla `--gonder "a" --bekle "bulunamadi"` → `bulunamadi` beklenir.
5. Temizlik (**atlanmaz**; 3. adım başladıysa, sonrası başarısız olsa bile yapılır):
   `seri --sure 8 --gecikme 3 --gonder "s 149"` → `deleteModel = 0`. Kart parmak bekliyorsa önce EN'e bastır.
   Son olarak adım 1'i yinele: `kayitli sablon=` **ilk sayıyla aynı** olmalı.

### Hareket kontrolü

Testler geçtiyse gevşek kablo için son bir tarama yap. `ornek_02_i2c_tarama` yeniden yüklenir ve `seri --sure 30` çalıştırılır.
Kimse kablolara dokunmadan **her taramada 3 cihaz** çıkmalı ve kart yeniden başlamamalı. Arada 2 ya da 0 çıkıyorsa SDA, SCL, 3V3 ve GND kabloları
(USB çıkarıldıktan sonra) sıkılır. Enerji varken kablolar oynatılarak test yapılmaz.

---

## 7. Ana program (DonanımV1)

**Bu adım atlanmaz.** Aksi halde kartta test programı kalır.

1. §5.5 ile **`esp32dev`** ortamını yükle.
2. Açılış: `seri --sure 25 --reset --bekle "Wi-Fi: Yoklama-D1"`
   Beklenen: `Parmak izi yoklama cihazi` ve `Wi-Fi: Yoklama-D1  ->  http://192.168.4.1/api/durum`.
   `RTC BULUNAMADI`, `OLED BULUNAMADI` ve `LittleFS ACILAMADI` **çıkmamalı**. Gelmeyen yazı, açılışı kaçırmaktan olabilir:
   komutu yinele, kullanıcı dinlerken EN'e bassın.
3. Durum: `seri --sure 15 --gecikme 5 --gonder "durum" --gonder "GET /api/durum" --gonder "GET /api/dersler"`

| Alan | Beklenen |
|---|---|
| `sensor` (`durum`) | `1` |
| `rtc` (`durum`) | `1` |
| `bos_bellek` (`durum`) | 60000'den büyük |
| `sablon` (`durum`) | §5.3'te okunduysa onunla, yoksa test 7'deki ilk sayıyla aynı |
| Ders listesi (`GET /api/dersler`) | §5.3'te okunduysa aynı |
| `mod` | Normalde `BEKLEME`. `DERS` ya da `SINAV` ise yarım kalmış oturum vardır. Kapatma, kullanıcıya söyle |

4. Parmak: `mod=BEKLEME` iken kullanıcı bir kez parmak okutsun. `seri --sure 20` dinlerken seri porta sonuç yazılmaz; sonucu
   kullanıcı söyler. Kayıtlı parmak → yeşil LED ve öğrenci bilgisi. Kayıtsız parmak → kırmızı yanıp sönme ve buzzer.
   Hiç tepki yoksa `config.h`'de `FP_TOUCH_VAR 0` olduğunu kontrol et.
   Ekranda "SAATİ EŞİTLEYİN" yazabilir. RTC'de pil olmadığı için bu normaldir, kullanıcı Wi-Fi adımında eşitler.
5. Dayanıklılık: `seri --sure 120 --gecikme 100 --gonder "durum"`. Kimse karta dokunmasın. `Brownout`, `Guru Meditation` ve tekrar
   eden `rst:0x…` çıkmamalı, sondaki `durum` cevabı gelmeli. (Ana program boştayken hiçbir şey yazmaz, sessizlik normaldir.)
   Bu, Wi-Fi ağı açık ama istemci bağlı değilken yapılan kısa bir kontroldür; 2 saatlik testin yerine geçmez.

---

## 8. Sorun olursa

Kablo değiştirmeden önce **her zaman USB çıkarılır**. Her seferinde tek şey değiştirilir ve aynı test yinelenir.

| Belirti | Olası neden ve yapılacak |
|---|---|
| I²C'de 0 cihaz | SDA D21'de mi (**D19 değil**; daha önce bu hata yapıldı), SCL D22'de mi? 3V3 ve GND rayları? |
| Yalnız `0x3C` yok | OLED'in GND/VCC sırası, 1c, 5c. Adres `0x3D` ise kullanıcıya söyle (`config.h` → `OLED_ADRES`) |
| `0x57` ve `0x68` yok | RTC'nin VCC, GND, 1d ve 5d bağlantıları. 6 pinli taraf mı kullanılmış? |
| Yalnız `0x68` ya da yalnız `0x57` yok | RTC modülünü çıkarıp tak. Sürerse modül arızalı olabilir. Ana program `0x57`'yi kullanmaz |
| OLED boş ama `0x3C` var | `ornek_03`'ü yeniden yükle, EN'e bastır, temaslara bak |
| Bir LED rengi yok | O satırdaki kablo ve direnç. Daha önce mavi, D32 kablosu bir alt satıra takıldığı için yanmadı (33a olmalı) |
| Renkler karışık | LED bacakları ters. Katot (en uzun bacak) 31h'de mi? |
| Hiç LED yanmıyor | 31j → sağ mavi ray kablosu ve iki GND rayı arasındaki köprü |
| Buzzer hiç ötmüyor | VCC (3V3), GND, 25a ve 25c |
| Buzzer ilk 3 sn'de ötüyor | Aktif seviye ters. Önceki ölçüm HIGH'tı; önce kabloya bak, kodu kullanıcıya sormadan değiştirme |
| `AS608 CEVAP VERMIYOR` | Sensör TX → 10c, sensör RX → 15h, direnç 15e–15f, V+ ve GND. Kablo rengine değil **etikete** bak. TX/RX ters olabilir |
| Sensör bulundu, `TOUCH` hep aynı | T-3V3 → 3V3 ve T-OUT → 20c, D27 → 20a |
| Parmak okunmuyor | Sensör yüzeyi temiz ve kuru olsun. `ornek_08`'deki `a` komutuyla dene |
| Tekrar eden `rst:0x1 (POWERON_RESET)` | Gevşek 3V3, GND ya da EN teması |
| `Brownout` | Kısa, kaliteli kablo ve bilgisayarın başka USB girişi (hub yok). Sürerse dur ve bildir: 3V3–GND arasına, sensörün yanına 100 µF + 100 nF eklenmesi planlanmıştı. VIN'e kondansatör ekleme kararını kullanıcı verir (§2: VIN boş kalır) |
| `waiting for download` | Kart yükleme modunda: BOOT bırakılır, EN'e basılır |
| Hiç veri yok | Port doğru mu? Dinlerken EN'e bastır. Programı yeniden yükle |
| PowerShell'de `>>` | Komut eksik yapıştırılmış: Ctrl+C, sonra komutu yeniden yapıştır |
| `running scripts is disabled` | Ortamı etkinleştirme, `.venv\Scripts\python.exe` yolunu doğrudan kullan |
| `The system cannot find the path` (derlemede) | Yolda Türkçe karakter ya da boşluk vardır (§4.1 ve §4.2) |

Yedek kart **kullanılan karttır**. İlk kart yükleme kabul etmediği için ayrıldı, onu takma. Kullanılan kart da hiçbir yüklemeyi
kabul etmezse kullanıcıya söyle. USB çıkarılıp bütün kablolar söküldükten sonra kart tek başına, boş olarak denenebilir.

---

## 9. Rapor, sonra dur

`WindowsKurulum/KONTROL_RAPORU.md` dosyasını yaz (commit etme). İçeriği:

- Tarih, COM portu, `pio --version`, dal ve commit (`git log -1 --oneline`).
- Tablo: **Parça · Test · Beklenen · Görülen · Kaynak (seri port / kullanıcı gözlemi / ölçüm) · Sonuç**. Sonuç yalnız
  **GEÇTİ**, **KALDI**, **UYARI** ya da **YAPILMADI** olabilir. Satırlar: kablo kontrolü, kısa devre ölçümü, kart ve USB, I²C, OLED,
  RTC, LED, buzzer, sensör bağlantısı, parmak kaydı ve arama, T-OUT, ana program, bellek, 120 sn dayanıklılık.
- Şablon sayısı ve dersler: önce ve sonra. 149'un silindiği.
- Bulunan sorunlar, yapılan düzeltmeler, kalan riskler. Karta son yüklenen program: **`esp32dev`**.

Kullanıcıya kısa bir özet ver ve aşağıdaki Wi-Fi adımlarını ilet. **Bundan sonra dur, kullanıcının mesajını bekle.**

---

## 10. Wi-Fi testleri (kullanıcı yapar)

İnternet gideceği için **Claude Code bu ağdayken çalışmaz**. Bu bölümü önceden açık tutun; komutları ayrı bir PowerShell
penceresinde çalıştırın.

### 10.1 Bağlanma

1. Kart USB'ye takılıyken Windows'ta **`Yoklama-D1`** ağına bağlanın (şifre `yoklama123`). "İnternet yok" uyarısı normaldir.
   Windows başka ağa geçerse o ağ için "Otomatik bağlan"ı kapatın. VPN açıksa kapatın.
2. Tarayıcıda `http://192.168.4.1/api/durum` adresini açın. JSON metni görünmeli.
3. Siteyi başlatın:

   ```powershell
   Set-Location C:\proje\FingerprintDevice
   $env:CIHAZ_ADRES = "http://192.168.4.1"
   .venv\Scripts\python.exe -m streamlit run Kodlar\site\app.py
   ```

   Tarayıcıda `http://localhost:8501` açılır. Streamlit ilk açılışta e-posta sorarsa boş bırakıp Enter'a basın. Yan panelde
   **Bağlı** yazmalı, adres `http://192.168.4.1` olmalı. Durdurmak için Ctrl+C.
4. **Saati eşitle**'ye basın. RTC'de pil olmadığı için USB her çıkıp takıldığında bunu yineleyin.

### 10.2 Excel ve parmak kaydı

1. **Dersler** sayfasında kartta **olmayan** bir kodla (ör. `TEST10`) `WindowsKurulum\ornek_excel\ogrenci_listesi_10.xlsx`
   dosyasını yükleyin → "10 öğrenci okundu" yazmalı.
2. **Kayıt Modu**'nda parmakları kaydedin. Her öğrenci için **farklı bir parmak** gerekir. Tek kişi kendi 10 parmağıyla deneyebilir.
   İstemediğinizi siteden atlayın. Parmağı başka bir derste başka bir öğrenciye kayıtlı olan kişi bu denemede o parmağı kullanmasın.
3. Başka bir kodla (ör. `TEST5`) `ogrenci_listesi_5.xlsx` dosyasını yükleyin → "5 öğrenci okundu". 10 kişilik listede parmağı kaydedilmiş
   olanlar burada **yeniden okutulmadan** "kayıtlı" görünmeli. Bu öğrenciler: 99020008, 99020002, 99020005, 99020010 ve 99020004.

### 10.3 Yoklama ve çıkış okutması (beklemeden)

`saat_ilerlet.py` cihazın saatini ileri alır. **Yalnız test dersinde kullanın.** Sitenin açık olduğu pencereden ayrı bir
PowerShell açın:

```powershell
Set-Location C:\proje\FingerprintDevice
.venv\Scripts\python.exe WindowsKurulum\araclar\saat_ilerlet.py 22
```

Aşağıda A, B, C ve D, `TEST10` dersinde parmağı kaydedilmiş dört öğrencidir. Adımları arada uzun süre beklemeden uygulayın.

**Deneme 1: 50 dakikalık ders**

| # | Yapılacak | Beklenen |
|---|---|---|
| 1 | `TEST10` için yoklama başlatın: önerilen başlangıç saati (en çok 5 dk sonrası). Çıkış saatini önce 40 dk, sonra 50 dk sonrası yapın | 40 dk'da düğme pasif; 50 dk'da ders başlar, geri sayım görünür |
| 2 | A ve B okutsun | İkisi de **Geldi** |
| 3 | `saat_ilerlet.py 22`, sonra C okutsun | **Geç geldi** |
| 4 | `saat_ilerlet.py 20`, sonra A, C ve girişi olmayan D okutsun; B okutmasın | "ÇIKIŞ OKUTMASI AÇIK"; A ve C → **Çıkış alındı**, D → **Yalnız çıkış** |
| 5 | `saat_ilerlet.py 30` | Oturum birkaç saniye içinde kendiliğinden kapanır |
| 6 | Son yoklama tablosuna bakın | A **0**, B **0,5**, C **0,5**, D **0,5**, hiç okutmayanlar **1** |
| 7 | `saat_ilerlet.py --esitle` | Saat bilgisayarınkiyle aynı olur |

**Deneme 2: erken bitirme.** Aynı ders için ilk denemedekinden **farklı bir başlangıç saati** seçin (aynı saat reddedilir) ve çıkış saatini başlangıçtan 90 dk sonra yapın.

| # | Yapılacak | Beklenen |
|---|---|---|
| 1 | Yoklamayı başlatın; A okutsun | **Geldi** |
| 2 | "Dersi erken bitir" bölümünü açın | Düğme pasif, kalan süre yazar |
| 3 | `saat_ilerlet.py 42` (başlangıç en çok 10 dk sonrasıysa; 30. dk geçilir) | Düğme etkin. Çıkış henüz kapalı |
| 4 | Onay kutusunu işaretleyip **Dersi erken bitir**'e basın | Çıkış okutması hemen açılır, **15 dk** sayar |
| 5 | A okutsun, sonra `saat_ilerlet.py 12` | **Çıkış alındı**; oturum **hâlâ açık** |
| 6 | `saat_ilerlet.py 4` | Oturum kapanır, A'nın devamsızlığı 0 |
| 7 | `saat_ilerlet.py --esitle` | Saat düzelir |

Geç gelip çıkış okutmayanın devamsızlığı **1** olur. Bunu denemek için Deneme 1'i başka bir başlangıç saatiyle yineleyin ve C'ye
çıkış okutmayın.

### 10.4 Diğer denemeler

- **Sınav:** salon boyutunu girin, parmak okutun. Ekranda ve sitede aynı koltuk görünmeli.
- **İndirme:** yoklama tablosunu Excel olarak indirip açın; `cikis_saati` sütunu olmalı.
- **Elektrik kesintisi:** açık ders varken EN'e basın. Kart açılınca oturum ve okutmalar korunmalı. USB'yi çıkarırsanız
  RTC pilsiz olduğundan saat sıfırlanır; **Saati eşitle** gerekir.
- Saati ileri aldığınız her denemeden sonra, **oturum kapandıktan sonra** `--esitle` yapın.

Arka arkaya derslerde: oturum, ders bitiminden 10 dk (erken bitirilirse 15 dk) sonrasına kadar açık kalır. Sonraki yoklama ancak bu oturum kapanınca başlatılabilir.

Deneme bitince Ctrl+C ile siteyi kapatıp internetli ağınıza dönün. Sonra Claude Code'a neyin çalıştığını, neyin çalışmadığını ve
eklemek istediklerinizi yazın.
