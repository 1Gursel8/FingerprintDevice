> ⚠ GEÇERSİZ — ESKİ PLAN. Güncel kararlar `Planlama/KARARLAR.md`; bkz. `_GECERSIZ_OKU_BENI.md`.

# PROJE REHBERİ: Parmak İzi Yoklama Cihazını Adım Adım Kurmak

> Ekip için okunabilir rehber: sistem nasıl çalışır, devre nasıl kurulur, breadboard'dan lehime nasıl geçilir, ders günü nasıl kullanılır.
> Ayrıntıların kaynağı: `PROJE.md` (hedefler, plan), `SISTEM_MIMARISI.md` (yazılım), `DEVRE_YAPISI.md` (devre), `TESTLER.md` (testler).

## İçindekiler
1. Sistem bir bakışta
2. Bir okutma nasıl işler
3. Ders kuralları
4. Sınav ve oturma düzeni
5. Donanım ve devre
6. Parça yakmamak için beş kural
7. Breadboard kurulumu
8. Breadboard'dan lehimli karta geçiş
9. Yazılım nasıl çalışır
10. Ders günü kullanım
11. Plan ve testler
12. Sık karşılaşılan sorunlar

---

## 1. Sistem bir bakışta

Sınıf kapısına konan küçük bir cihaz, öğrencileri parmak izinden tanır. Hoca laptopundan dersi veya sınavı başlatır; öğrenciler girişte (ve derste çıkışta) parmak okutur. Cihaz her okutmada kararı kendisi verir (zamanında, geç, devamsız; sınavda oturma yeri), kaydı kendi flash belleğine yazar ve ekranda gösterir. Laptoptaki küçük bir Python programı kayıtları cihazdan çeker, Excel'e yazar ve monitörde canlı liste gösterir.

![Sistemin parçaları ve veri akışı](sekiller/sistem.png)

| Parça | Ne yapar |
|---|---|
| ESP32 | Beyin: kurallar, kayıt, kendi Wi-Fi ağı (`Yoklama-D1`), web paneli |
| AS608 sensör | Parmak izini okur ve kendi içinde eşleştirir; ESP32'ye şablon numarasını verir |
| OLED ekran | Her okutmada öğrencinin **adı soyadı, numarası, yoklama durumu ve saati**; sınavda **koltuğu**; beklerken açık oturum ve giren sayısı |
| RGB LED ve buzzer | Renk ve bip ile hızlı geri bildirim (yeşil = tamam, sarı = uyarı, kırmızı = ret) |
| DS3231 saat | İnternet olmadan doğru saat (pilli) |
| BTN1 / BTN2 | BTN1: cihaz bilgisini göster · BTN2: öğrenci kaydını iptal et |
| Laptop | Tarayıcıda panel (ders/sınav başlat, öğrenci kaydet) + Python alıcı (Excel, canlı liste) |

Ek bir bellek kartı (SD) gerekmez: kayıtlar ESP32'nin kendi flash belleğinde tutulur (yaklaşık 7000 okutma sığar).

---

## 2. Bir okutma nasıl işler

1. Öğrenci parmağını sensöre koyar.
2. AS608 parmağı kendi hafızasındaki şablonlarla karşılaştırır, ör. "1 numaralı şablon" der.
3. ESP32, 1 numaralı şablonun Ahmet Yılmaz (99011001) olduğunu bulur; dersin hangi dakikasında olunduğuna bakarak kararı verir.
4. Kayıt **önce flash belleğe** yazılır, sonra geri bildirim verilir: öğrenci yeşil ışığı gördüyse kaydı kalıcıdır.
5. OLED'de 2 saniye boyunca sonuç görünür:

```
Ders okutması             Sınav okutması
  Ahmet Yılmaz              Ayşe Demir
  99011001                  99011002
  ZAMANINDA                 Koltuk:
  13:04                     C2-Sol   (büyük punto)
```

6. Laptoptaki alıcı en geç 1 saniye içinde kaydı çeker; Excel ve canlı liste güncellenir.

| Durum | LED | Bip | OLED |
|---|---|---|---|
| Zamanında, katıldı, sınava girdi, teslim | Yeşil | 1 kısa | Ad soyad, numara, durum, saat (sınavda koltuk) |
| Geç | Sarı | 2 kısa | Ad soyad, numara, `GEÇ`, saat |
| Erken çıkış, yoklama kapandı | Kırmızı | 1 uzun | Ad soyad, numara, mesaj |
| Tanınmadı | Kırmızı | 2 kısa | `Tanınmadı` |
| Zaten kaydınız var, bu derse kayıtlı değil, açık oturum yok | Sarı | yok | Mesaj |

---

## 3. Ders kuralları

Hoca panelden dersi başlattığı an **0. dakikadır**. Ders süresi ders listesinde yazılıdır (ör. 100 dk).

![Ders zaman çizelgesi (100 dakikalık ders örneği)](sekiller/ders_zaman.png)

- **Giriş:** ilk 10 dk **ZAMANINDA**, 10–15 dk arası **GEÇ**. 15. dakikadan sonra giriş alınmaz ("Yoklama kapandı").
- **Çıkış:** girişten en az 5 dk sonra okutulan ikinci parmak çıkıştır; ders bitişinden sonra 15 dk'ya kadar alınır.
- Derste kalınan süre, ders süresinin **%70'inden azsa** çıkış **ERKEN ÇIKIŞ** sayılır.
- **Ders sonucu:** hiç gelmeyen, çıkış okutmayan veya erken çıkan **DEVAMSIZ**; diğerleri giriş durumuyla (ZAMANINDA veya GEÇ) kalır.
- Oturum, bitiş + 15 dk dolunca ya da hoca "Bitir"e basınca kapanır; sonuçlar Excel'in **Ozet** sayfasına yazılır.

---

## 4. Sınav ve oturma düzeni

Hoca panelden sınavı başlatır. Öğrenci girişte parmak okutur: hem **yoklaması alınır** hem de **koltuğu atanır**. Giriş ilk 15 dk açıktır. Sınav sonunda ikinci okutma **TESLİM** demektir.

**Salon sabittir:** 6 sıra (A–F) × 4 sütun = 24 masa, her masada 2 kişi (Sol, Sağ) → 48 koltuk.

![Salon: 48 koltuk; kırmızı öğrencinin turuncu komşuları](sekiller/salon.png)

**Komşu sayılanlar:** aynı masadaki eş, yan masada bitişik oturan, önündeki ve arkasındaki.

**Komşu olamayacak iki öğrenci:**
1. Numaraları arasındaki fark **2 veya daha az** olanlar,
2. Aynı **proje grubundakiler**,
3. **Önceki bir sınavda aynı masada oturmuş** olanlar (cihaz her sınav sonunda masa eşlerini kaydeder).

Cihaz, boş koltuklar arasından hiçbir komşusuyla çakışmayanlardan **rastgele** birini seçer. Böyle koltuk kalmazsa en az çakışmalı olanı verir. Test verisindeki 25 öğrencilik sınavda (B06) her denemede çakışmasız yerleşim bulunmalıdır.

**Sınav sonucu:** gelmeyen DEVAMSIZ; giren ama teslim okutmayan TESLİM YOK; teslim eden SINAVA GİRDİ.

---

## 5. Donanım ve devre

![Devre şeması (kaynak: DEVRE_YAPISI.md)](DEVRE.png)

| Modül | Bağlantı (ESP32 pini) | Not |
|---|---|---|
| AS608 | V+ ve Vt → **3V3**, TX → GPIO16, RX → GPIO17, TOUCH → GPIO27, GND | Kablo renklerine güvenme, pin yazısına bak |
| OLED | GND, VCC → **3V3**, SCL → GPIO22, SDA → GPIO21 | Pin sırası **GND-VCC-SCL-SDA** |
| DS3231 | VCC → **3V3**, SCL → GPIO22, SDA → GPIO21, GND | Pil takmadan önce şarj direnci sökülür |
| RGB LED | R → 220 Ω → GPIO25, G → 100 Ω → GPIO26, B → 100 Ω → GPIO32, uzun bacak → GND | Asla dirençsiz değil |
| Buzzer modülü | VCC → **3V3**, I/O → GPIO13, GND | Aktif seviyesi ilk gün ölçülür |
| BTN1 / BTN2 | 1 kΩ üzerinden GPIO14 / GPIO33, diğer uç GND | |
| C1 470 µF | VIN (+) – GND (−) | Çizgili bacak GND'ye |
| C2a 100 µF + C2b 100 nF | 3V3 – GND, sensörün yanında | Sinyale bağlanmaz; ani akımı karşılayan yerel depo |

GPIO 5, 18, 19, 23 boş bırakılır. GPIO 0, 2, 12, 15 (açılışı etkileyen pinler) kullanılmaz.

---

## 6. Parça yakmamak için beş kural

> ⛔ **Bu beş kural her bağlantıda geçerlidir.**

1. **Bütün modüller 3V3'ten beslenir.** Breadboard'da 5 V rayı hiç kurulmaz. ESP32 pinleri 5 V'a dayanmaz.
2. **Kablo takıp çıkarırken USB çıkarılır.**
3. **AS608'in kablo renklerine güvenilmez.** Pinler modülün üzerindeki yazıdan eşlenir.
4. **DS3231'e CR2032 pil takmadan önce şarj direnci sökülür.** Pil şarj edilemez; şişebilir veya akabilir.
5. **Modüller teker teker eklenir.** Her eklemeden sonra multimetreyle 3V3–GND arasında kısa devre olmadığı ölçülür.

---

## 7. Breadboard kurulumu

**Yerleşim:** 30 pinli ESP32 tek breadboard'da yer bırakmaz; **iki breadboard yan yana** konur, ESP32 ortaya oturur. Raylarda yalnız **3V3 (kırmızı)** ve **GND (siyah)** vardır; kullanılmayan + rayı bantla kapatılır. Bazı breadboard'larda raylar ortadan bölünmüştür; süreklilik ölçülür, gerekirse köprü takılır. ESP32 pinleri asla ray deliklerine takılmaz.

**Kurulum sırası** (her adım: USB çıkar → bağla → ölç → USB tak → test et):
1. **Yalnız ESP32:** blink yükle; 3V3 pini ≈3,3 V, VIN ≈4,5–5,0 V olmalı.
2. **Raylar:** 3V3 ve GND raylarını bağla; USB takmadan 3V3–GND ve VIN–GND kısa devre ölçümü.
3. **OLED:** I²C taraması 0x3C göstermeli; ekranda Türkçe harf testi.
4. **DS3231:** tarama 0x68 ve 0x57; saat ayarla ve oku.
5. **RGB LED + dirençler:** kırmızı, yeşil, mavi, sarı, beyaz.
6. **Butonlar + 1 kΩ:** seri portta basıldı/bırakıldı.
7. **Buzzer:** önce VCC=3V3 ve GND bağlıyken I/O ucunu boşta ölç (≈0 V → HIGH ile öter; ≈3,3 V → LOW ile öter), sonra GPIO13'e bağla.
8. **En son AS608:** önce yalnız V+ ve GND, ölç; sonra Vt; sonra TX/RX/TOUCH. `verifyPassword()` başarısızsa ilk iş TX ile RX'in yerini değiştir.

**Her yeni bağlantıdan sonra kontrol listesi:**
- [ ] USB çıkarıldı, bağlantı yapıldı.
- [ ] 3V3–GND, VIN–GND, VIN–3V3 arasında kısa devre yok (kondansatör takılıyken değer önce düşük görünüp yükselir, bu normaldir; 0 Ω'da sabit kalıyorsa kısa devre).
- [ ] Hiçbir modül VIN'e gitmiyor.
- [ ] Elektrolitik ve LED doğru yönde.
- [ ] USB takıldı; 10 sn içinde ısınan parça yok; seri monitörde reset döngüsü veya `Brownout` yok.

Ölçümler (`DEVRE_YAPISI.md` §8): ESP32 modülü WROOM-32 mi, AS608 kapasitesi ve TOUCH seviyesi, buzzer aktif seviyesi, I²C adresleri, Türkçe font, DS3231 şarj direnci sökümü.

---

## 8. Breadboard'dan lehimli karta geçiş

Lehime **ancak her şey breadboard'da çalıştıktan sonra** (Faz 6) geçilir. Lehim geri alınması zor bir adımdır.

**Yerleşim (7×9 cm çift yüzlü pertinaks):**
- ESP32 ve DS3231 **dişi header soketlere** takılır, asla doğrudan lehimlenmez (arızada yedek kart takılır).
- Dirençler, C1 ve C2 karta lehimlenir. Kartta bir 3V3 bara ve bir GND bara oluşturulur.
- AS608, OLED, LED, butonlar ve buzzer **erkek header + dişi-dişi kablo** ile bağlanır.
- Header gruplarının yanına kalemle etiket yaz (ör. `FP: V+ TX RX GND T Vt`); elektrolitiklerin kutbunu karta yaz.

> ⛔ **Ters takma:** ESP32 sokete 180° ters takılabilir ve güç pinleri yanlış yere düşer. Karta **"USB bu yönde →"** yaz, EN pininin yerini işaretle. OLED kablolarını tek konnektörde topla (GND/VCC yer değiştirirse OLED yanar). Her soket takışından sonra kısa devre ölçümünü tekrarla.

**Lehim kuralları:**
- ⛔ Lehim yaparken **USB takılı olmaz**, ESP32 ve modüller sokette olmaz. DS3231'de söküm yaparken pil çıkarılır.
- Göz koruması kullan; lehimden önce topraklı metale dokun (statik elektrik). Havya standında durur, ortam havalandırılır, lehimden sonra eller yıkanır.
- Soketleri lehimlerken hizalama için ESP32 yerine yedek erkek header takılır.
- Her noktaya **≤3 sn** temas. İyi lehim parlak ve koni şeklindedir; mat ve top şeklinde olan soğuk lehimdir, yeniden ısıtılır.
- Çift yüzlü kartta **iki yüz de** büyüteçle köprü için kontrol edilir. Flaks artıkları izopropil alkolle temizlenir.
- Açık uçlar ve metal buton tırnakları makaronla yalıtılır; kapaktaki modüller M3 aralayıcıyla karttan uzak tutulur.

**Lehim sonrası ilk enerji:**
1. Modüller takılı değilken: 3V3 bara–GND ve VIN–GND kısa devre yok; komşu pinler arasında süreklilik yok.
2. Her hat pin tablosuna göre uçtan uca "bip" testiyle doğrulanır.
3. Yalnız ESP32 takılır → blink ve 3V3 ölçümü.
4. Modüller breadboard'daki sırayla, her seferinde USB çıkarılarak eklenir.
5. Kutu kapalıyken 2 saatlik çalışma testi (T15) yapılır; regülatör sıcaklığı elle kontrol edilir.

---

## 9. Yazılım nasıl çalışır

**Cihaz (ESP32, C++ / PlatformIO):** `loop()` küçük bir durum makinesidir; hiçbir yerde beklemez. Web panelinden gelen istekler komut olarak sıraya konur, dosyalara yalnız `loop()` yazar. Kurallar ve oturma, Arduino'dan bağımsız saf C++ kütüphanelerindedir; bilgisayarda test edilir.

![Cihazın durum makinesi](sekiller/durum.png)

**Cihazdaki dosyalar** (flash bellek): `ogrenciler.csv` (şablon no, numara, ad, soyad, grup, dersler), `dersler.csv` (kod, ad, süre), `kayitlar.csv` (her okutma ve sonuç), `yanyana.csv` (önceki sınavların masa eşleri), `oturum.json` (açık oturum; cihaz yeniden başlarsa oturum kaldığı yerden sürer).

**Web paneli** (`http://192.168.4.1`, laptop `Yoklama-D1` ağına bağlıyken): ders/sınav başlat ve bitir, canlı oturum listesi ve sınavda koltuk haritası, öğrenci kaydı ve silme, ders listesi, saati laptoptan eşitleme, kayıtları indirme.

**Python alıcı** (laptopta): her saniye cihazdan yeni kayıtları çeker (`/api/kayitlar?sonra=N`), `receiver/veri/` içinde her oturum için bir Excel dosyası (**Kayitlar** ve **Ozet** sayfaları) yazar ve `http://127.0.0.1:5050` adresinde canlı liste gösterir. Bağlantı koparsa cihaz kayıt almaya devam eder; alıcı yeniden bağlanınca eksikleri çeker.

---

## 10. Ders günü kullanım

1. Cihazı USB adaptöre tak; OLED'de bekleme ekranı görünür.
2. Laptopu **`Yoklama-D1`** Wi-Fi ağına bağla.
3. `receiver` klasöründe `baslat.bat` ile alıcıyı aç; tarayıcıda `http://127.0.0.1:5050` canlı liste.
4. Başka bir sekmede panel: `http://192.168.4.1`. Gerekirse **"Saati eşitle"**.
5. **Ders** veya **Sınav** seç, dersi seç, **Başlat**.
6. Öğrenciler okutur; OLED'de adı, numarası, durumu (sınavda koltuğu) görünür; canlı liste dolar.
7. Ders sonunda süre dolunca oturum kendiliğinden kapanır ya da **Bitir**'e basılır. Excel dosyası `receiver/veri/` içindedir.

**Yeni öğrenci kaydı:** panelde numara, ad, soyad, proje grubu (varsa) ve dersleri gir → **Kaydet** → OLED'deki yönergeyle parmağı iki kez okut. BTN2 kaydı iptal eder.

> Parmak izi biyometrik kişisel veridir. Testlerde yalnız ekip ve **açık rızası alınmış** gönüllüler katılır; test bitince şablonlar ve gönüllü bilgileri silinir, hiçbiri repoya yüklenmez.

---

## 11. Plan ve testler

| Faz | Tarih | İş |
|---|---|---|
| 0 | 14–16 Kas | Windows ortamı, repo, blink |
| 1 | 15–19 Kas | Modüller tek tek breadboard'da + ölçümler |
| 2 | 17–21 Kas | Kural ve oturma kütüphaneleri + testler; dosyalar, saat, seri komutlar |
| 3 | 20–24 Kas | Uçtan uca Ders (sensör, ekran, oturum) |
| 4 | 23–27 Kas | Web paneli + Python alıcı + Excel |
| 5 | 26–29 Kas | Sınav ve oturma |
| 6 | 29 Kas – 3 Ara | Lehim, kutu, 2 saat testi, rapor, video |
| — | **04.12** | **Proje Kontrolü 1** (01.12'den sonra yeni özellik yok) |
| 7 | 5–10 Ara | Geri bildirim düzeltmeleri |
| — | **11.12** | **Proje Kontrolü 2** |

Testler beş katmandadır (ayrıntı `TESTLER.md`): **B** bilgisayarda kural testleri, **A** Python alıcı testleri, **C** sensörsüz cihaz testleri (seri porttan `okut <id>`), **D** modül testleri, **T** gerçek parmakla sistem testleri. Yapay zekâ sentetik test verisini (`araclar/test_verisi_uret.py`, uydurma 25 öğrenci) ve B/A testlerini üretebilir; yükleme, gerçek parmak, ölçüm ve gözlem ekip işidir.

İleride eklenebilecek ama şu an yapılmayacak özellikler `EKLENECEK_SONRA.md`'dedir.

---

## 12. Sık karşılaşılan sorunlar

| Belirti | Olası neden | Çözüm |
|---|---|---|
| Kart yüklenmiyor / COM portu yok | Veri kablosu değil, sürücü eksik, seri monitör açık | Başka kablo; CP210x/CH340 sürücüsü; seri monitörü kapat |
| Seri portta `Brownout detector was triggered` | Zayıf kablo/adaptör, kondansatör yok | Kısa kaliteli kablo, ≥1 A adaptör, C1 ve C2'yi tak |
| AS608 `verifyPassword` başarısız | TX/RX ters, Vt bağlı değil, yanlış hız | TX↔RX değiştir; 57600 baud; pin yazısını kontrol et |
| Parmak koyunca hiçbir şey olmuyor | TOUCH seviyesi beklenenden farklı | TOUCH'ı ölç; gerekirse 100 ms sorgulama yedeği |
| OLED'de Türkçe harf yerine boşluk | Font Türkçe harf içermiyor | `_te` sonekli U8g2 fontu |
| I²C taramasında cihaz yok | SDA/SCL ters, besleme yok | GPIO21 = SDA, GPIO22 = SCL; 3V3 ölç |
| Buzzer hiç susmuyor | Aktif seviye ters | `BUZZER_AKTIF_SEVIYE`'yi ölçüme göre ayarla |
| Canlı liste "Cihaza bağlı değil" | Laptop başka ağda | `Yoklama-D1` ağına bağlan |
| Excel güncellenmiyor | Dosya Excel'de açık | Kapat; kayıtlar kaybolmaz, 10 sn sonra yazılır |
| `uploadfs` sonrası öğrenciler gitti | `uploadfs` tüm dosyaları siler | Öncesinde panelden öğrenci ve kayıt listesini indir |
