> ⚠ GEÇERSİZ — ESKİ PLAN. Güncel kararlar `Planlama/KARARLAR.md`; bkz. `_GECERSIZ_OKU_BENI.md`.

# PROJE: Parmak İzi Tabanlı Akıllı Yoklama ve Sınav Oturma Düzeni Sistemi

> **Ders:** YTÜ BLM4021 Gömülü Sistemler · **Ekip:** 2 kişi · **Ana kart:** ESP32 (30 pin DevKit)
> **Proje Kontrolü 1:** 04.12.2026 · **Proje Kontrolü 2:** 11.12.2026 · **Özellik dondurma:** 01.12.2026
> **Geliştirme bilgisayarı:** Windows
>
> Bu dosya projenin ne olduğunu, hedeflerini, planını ve **kesinlikle eksik olmaması gerekenleri** anlatır. Devre için `DEVRE_YAPISI.md`, kod için `SISTEM_MIMARISI.md`, testler için `TESTLER.md` esastır.

---

## 1. Proje nedir?

Sınıf kapısına konan küçük bir cihaz, öğrencinin **parmak izini okuyarak** kim olduğunu bulur ve yoklamayı kendisi alır. Hoca dersi veya sınavı, laptopunun tarayıcısından cihazın sitesine girerek başlatır.

| Oturum | Ne olur? |
|---|---|
| **Ders** | Öğrenci girerken ve çıkarken parmağını okutur. Cihaz girişe göre **zamanında / geç** kararı verir; giriş süresi geçince yoklama kapanır. Erken çıkan, hiç gelmeyen veya çıkış okutmayan **devamsız** sayılır. |
| **Sınav** | Öğrenci girerken parmağını okutur: hem **yoklaması alınır** hem de ona **rastgele bir oturma yeri** verilir (ör. `C2-Sol`). Yakın numaralılar, aynı proje grubundakiler ve önceki sınavlarda yan yana oturmuş olanlar yan yana oturtulmaz. Çıkış okutması **teslim** sayılır. |

Cihaz kendi Wi-Fi ağını açar. Hocanın laptopu bu ağa bağlanır; laptoptaki Python programı kayıtları cihazdan çekip **Excel'e** yazar ve monitörde **canlı liste** gösterir.

### Bir okutmanın yolculuğu (Ders)
1. Hoca 13:00'te panelden "BLM4021 – Ders başlat"a basar (dersin süresi 100 dk olarak kayıtlı).
2. Ahmet 13:04'te parmağını koyar. AS608 sensörü kendi belleğinde arar: "1 numaralı şablon".
3. ESP32, 1 numaralı şablonun Ahmet Yılmaz (99011001) olduğunu bulur; ilk 10 dk içinde geldiği için **ZAMANINDA**.
4. Kayıt **önce cihazın flash belleğine** yazılır; sonra OLED ekranda öğrencinin adı soyadı, numarası, "ZAMANINDA" ve saat (13:04) görünür; yeşil LED yanar, kısa bip çalar.
5. Laptoptaki program kaydı bir saniye içinde çeker; Excel'e ekler, monitörde gösterir.
6. 14:42'de Ahmet çıkışta okutur: derste kaldığı süre yeterli, **KATILDI**. Oturum kapanınca sonucu **ZAMANINDA** olarak yazılır.

---

## 2. Hedefler

1. Sistem, öğrencileri parmak izi ile tanıyarak **numara, ad-soyad ve okutma saatini** kaydedecek.
2. Yeni öğrencilerin parmak izi kaydı **web paneli** üzerinden yapılacak.
3. **Ders modunda** öğrenciler giriş ve çıkışta parmak izi okutacak; sistem öğrenciyi **"zamanında", "geç" veya "devamsız"** olarak işaretleyecek, **erken çıkanları devamsız** sayacak.
4. **Sınav modunda** parmak izi okutan öğrenciye, **yakın numaralı öğrencilerin yan yana oturmasını engelleyecek** şekilde **rastgele oturma yeri** atanacak.
5. Her okutmada cihaz üzerindeki **ekran, LED ve buzzer** ile anlık geri bildirim verilecek.
6. Kayıtlar **Wi-Fi** üzerinden bilgisayara aktarılıp **Excel** dosyasına işlenecek ve **monitörde canlı** olarak gösterilecek.
7. Yukarıda belirlenen özelliklere ek yeni özellikler ilave edilebilir.

> Hedef 1: Excel'de her satır en az saat, numara, ad, soyad, olay ve durum içerir; sınavda ayrıca koltuk. Her oturumun dosyasında öğrenci başına tek satırlık **Özet** sayfası da vardır.
> Hedef 4: Yakın numaraya ek olarak aynı proje grubu ve önceki sınavlarda aynı masada oturmuş olma da engellenir.

### Başarı ölçütleri
| Ölçüt | Hedef |
|---|---|
| Okutmadan geri bildirime süre | Ortalama **< 1,5 sn** (20 ölçüm) |
| Okutmadan monitörde görünmeye süre | **≤ 3 sn** |
| Laptop kapalıyken kayıp | **0** (laptop açılınca hepsi gelir, çift satır olmaz) |
| Sınavda komşu çakışması (48 koltuk, 25 öğrenci) | **0** |
| Kesintisiz çalışma | **2 saat** donma/yeniden başlama yok |

---

## 3. Değerlendirme kriterleri (her biri 20 puan)

| Kriter | Nasıl karşılanır |
|---|---|
| **Özgünlük** | Giriş-çıkış takibi, zaman kuralları, kurallı rastgele oturma, cihazın kendi web sitesi, Excel'e canlı aktarım. Kullanılan hazır kütüphaneler `docs/kaynaklar.md`'de. |
| **Karmaşıklık** | UART (sensör), I²C (ekran, saat), PWM (LED), GPIO (buzzer, buton); cihazda web sunucusu ve dosya sistemi; bilgisayarda Python programı. |
| **İşlevsellik** | Demo günü kritik hatasız ve tekrarlanabilir çalışma. |
| **Sunum** | İki ekip üyesi de her parçayı anlatabilmeli; kod Türkçe yorumlu. |
| **Rapor ve video** | 5 sayfalık rapor + ≈3 dk demo videosu; test sonuç tablosu dahil. |

> Raporu zamanında teslim etmeyen veya kontrol tarihinde sunmayan öğrenci proje puanı alamaz.

---

## 4. Donanım özeti

| Bileşen | Görev | Bağlantı |
|---|---|---|
| ESP32-WROOM-32 DevKit (30 pin) | Beyin: kurallar, kayıt, Wi-Fi ağı, web sitesi | — |
| AS608 optik parmak izi sensörü | Parmak izini okur ve **kendi içinde eşleştirir**; ESP32'ye şablon numarası ve skor döner | UART |
| 0,96" OLED (SSD1306) | Her okutmada öğrencinin adı soyadı, numarası, yoklama durumu ve saati; sınavda koltuğu; beklerken açık oturum ve giren sayısı | I²C |
| DS3231 RTC + CR2032 | Doğru saat (internet gerekmez) | I²C |
| Ortak katotlu RGB LED | Renkli durum | 3 × PWM |
| Aktif buzzer modülü | Bip | 1 × GPIO |
| 2 buton | BTN1: cihaz bilgisi göster, BTN2: kaydı iptal et | 2 × GPIO |

Pinler, dirençler, besleme ve güvenlik kuralları: **`DEVRE_YAPISI.md`**. Kurulum iki aşamalıdır: önce **breadboard**, sorunsuz çalışınca **lehimli pertinaks + kutu**.

---

## 5. Kapsam

### 5.1 Çekirdek (04.12'de çalışmalı)
- [ ] Parmak izi ile öğrenci tanıma
- [ ] Web panelinden öğrenci kaydı ve silme; aynı parmağın iki kez kaydedilmemesi
- [ ] Web panelinden ders listesi (kod, ad, süre)
- [ ] Panelden Ders / Sınav başlatma ve bitirme; süre + 15 dk dolunca otomatik kapanma
- [ ] Ders kuralları: zamanında, geç, yoklama kapandı, çıkış, erken çıkış, devamsız
- [ ] Sınav: giriş = yoklama + kurallı rastgele koltuk, teslim, önceki sınav eşlerinin saklanması
- [ ] OLED + RGB LED + buzzer geri bildirimi
- [ ] DS3231 saati, panelden "Saati eşitle"
- [ ] Kayıtların flash bellekte saklanması, yeniden başlatmada oturumun sürmesi
- [ ] Python alıcı: kayıtları çekme, Excel (Kayıtlar + Özet), canlı liste

### 5.2 Sonra eklenebilecekler (hedef 7)
Şu an yapılmayacak, ileride eklenebilecek özellikler `EKLENECEK_SONRA.md`'dedir (salon düzeni ekleme, otomatik oturum, istatistikler, SD kart yedeği vb.). Çekirdek bitip test edilmeden başlanmaz.

---

## 6. Kurallar (özet)

Ayrıntı ve sınır değerleri: `SISTEM_MIMARISI.md` §5. `t` = oturum başladıktan sonra geçen dakika.

**Ders** (süre derse göre tanımlıdır, ör. 100 dk)
| Durum | Sonuç |
|---|---|
| Giriş, `t < 10` | ZAMANINDA |
| Giriş, `10 ≤ t < 15` | GEÇ |
| Giriş, `t ≥ 15` | "Yoklama kapandı" |
| Girişten sonra 5 dk içinde tekrar | "Zaten kaydınız var" |
| Çıkış, kalış < sürenin %70'i | ERKEN ÇIKIŞ |
| Çıkış, kalış ≥ %70 | KATILDI |
| Oturum `t > süre + 15`'te kapanır | Gelmeyen, erken çıkan, çıkış okutmayan → **DEVAMSIZ**; diğerleri giriş durumuna göre ZAMANINDA / GEÇ |

**Sınav**
| Durum | Sonuç |
|---|---|
| Giriş, `t < 15` | Sınava girdi + rastgele koltuk (OLED'de büyük puntoyla) |
| Giriş, `t ≥ 15` | "Sınav girişi kapandı" |
| Girişten sonra 5 dk içinde tekrar | "Zaten kaydınız var" + koltuk yeniden gösterilir |
| Sonraki okutma | TESLİM |
| Kapanışta | Gelmeyen → DEVAMSIZ; girip teslim okutmayan → TESLİM YOK |

**Salon:** 6 sıra (A–F) × 4 sütun masa, her masada Sol ve Sağ koltuk (48 koltuk). Bir öğrencinin komşuları: masa eşi, yan masada bitişik oturan, önündeki ve arkasındaki. Komşuyla numara farkı ≤ 2, aynı proje grubu veya önceki bir sınavda masa eşi olmak **çakışmadır**; çakışmasız koltuklardan biri rastgele seçilir.

**Geri bildirim:** yeşil + kısa bip (başarılı), sarı + iki bip (geç), kırmızı + uzun bip (yoklama kapandı / erken çıkış), kırmızı + iki bip (tanınmadı), sarı sessiz (uyarı). Tablo: `SISTEM_MIMARISI.md` §4.7.

---

## 7. Teslim edilecekler

| Ne | Nerede |
|---|---|
| Çalışan cihaz (kutulu) | — |
| Firmware, web paneli, Python alıcı | repo |
| Test sonuçları | `docs/test_sonuclari.md` |
| 5 sayfalık rapor, ≈3 dk demo videosu | `docs/` (kesin tarih hocadan öğrenilir; hedef 03.12) |
| Kullanılan hazır kaynaklar | `docs/kaynaklar.md` |

---

## 8. Zaman planı

| Faz | Tarih | İş | Kabul |
|---|---|---|---|
| 0 | 14–16 Kas | Windows ortamı, repo, blink | Yükleme çalışıyor; boş native test geçiyor |
| 1 | 15–19 Kas | Modülleri tek tek breadboard'da çalıştırma | Her modül çalışıyor, ölçümler `DEVRE_YAPISI.md` §8'de |
| 2 | 17–21 Kas | Kural ve oturma kütüphaneleri + testler; dosyalar, saat, seri komutlar | Native testler geçiyor; seri komutlar (`durum`, `saat`, `kayitlar`) çalışıyor |
| 3 | 20–24 Kas | Uçtan uca Ders (sensör, ekran, oturum) | C01, C02, T2–T6 cihazda geçiyor |
| 4 | 23–27 Kas | Web paneli + Python alıcı + Excel | Panelden ders başlatılıyor, öğrenci kaydediliyor; T1: okutma monitörde ≤ 3 sn |
| 5 | 26–29 Kas | Sınav ve oturma | T9–T12 geçiyor |
| 6 | 29 Kas – 3 Ara | Lehim, kutu, 2 saat testi, rapor, video | Tüm testler geçti |
| — | **04.12** | **Proje Kontrolü 1** | |
| 7 | 5–10 Ara | Geri bildirim düzeltmeleri, istenirse ek özellikler | |
| — | **11.12** | **Proje Kontrolü 2** | |

> Malzeme gelmeden önce Kişi B kural/oturma kütüphanelerini ve Python alıcıyı (sahte cihazla) bitirebilir. 01.12'den sonra yeni özellik yazılmaz.

**İş bölümü önerisi**
| Kişi A: donanım ve firmware | Kişi B: kurallar, alıcı, panel |
|---|---|
| Faz 1 modül testleri, sensör, ekran, saat | Kural ve oturma kütüphaneleri + testler |
| Oturum ve öğrenci kaydı akışı | Python alıcı, Excel, canlı sayfa |
| Lehim, kutu, demo videosu | Web paneli, rapor, test tabloları |

İkiniz de sistemin tamamını anlatabilmelisiniz.

---

## 9. Adım adım dikkat edilecekler

**⛔ = atlanırsa parça bozulur veya demo çöker · ✅ = kabul için şart**

### Faz 0: Windows ortamı
- ✅ VS Code + PlatformIO; Python 3.11+ ("Add Python to PATH"); git.
- ✅ ESP32'nin USB çipine göre sürücü (çipin üzerindeki yazı: CP2102 → Silicon Labs, CH340/CH9102 → WCH). Aygıt Yöneticisi'nde COM portu görünmeli. USB kablosunun **veri** taşıdığı denenir.
- ✅ Bilgisayarda test için MSYS2 + `pacman -S mingw-w64-ucrt-x86_64-gcc`, `C:\msys64\ucrt64\bin` PATH'e; `g++ --version` çalışmalı.
- ⛔ Proje yolu ve Windows kullanıcı adı Türkçe karakter/boşluk içermemeli; kullanıcı adında varsa PlatformIO'dan önce `PLATFORMIO_CORE_DIR=C:\.platformio`.
- ✅ Python sanal ortamı: `python -m venv .venv` → `.venv\Scripts\Activate.ps1` (engellenirse `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`).
- ✅ Yüklemeden önce seri monitör kapatılır; "Wrong boot mode" hatasında BOOT tuşu basılı tutulur.
- ✅ `.gitignore` ve `.gitattributes` (`SISTEM_MIMARISI.md` §3). CSV dosyaları Excel'de düzenlenip "CSV" diye kaydedilmez (Türkçe bozulur); VS Code kullanılır.

### Faz 1: Modülleri bağlama
- ⛔ **Tüm modüller 3V3'ten beslenir; breadboard'da 5 V rayı yoktur.** Kablo takıp çıkarırken USB çıkarılır. Modüller teker teker eklenir; her eklemeden sonra 3V3–GND arası kısa devre ölçülür.
- ⛔ AS608 kablo renklerine güvenilmez; pinler kartın yazısından eşlenir.
- ⛔ DS3231'e CR2032 takmadan önce şarj direnci sökülür (`DEVRE_YAPISI.md` §4.3).
- ✅ Her modül kendi test programıyla çalıştırılır; AS608 TOUCH seviyesi, buzzer seviyesi, sensör kapasitesi, I²C adresleri ölçülüp `DEVRE_YAPISI.md` §8'e yazılır. Devre fotoğrafı `docs/fotograflar/`.

### Faz 2: Kurallar ve dosyalar
- ✅ Kural ve oturma kodu **saf C++** (`Arduino.h` yok); her kural satırı ve sınır (`t` = 9/10, 14/15; tam %70) için test.
- ✅ Kayıt numaraları her kayıtta artar, yeniden başlatmada kaldığı yerden devam eder.
- ⛔ `uploadfs` cihazdaki **tüm dosyaları siler** (öğrenciler, kayıtlar, önceki sınav eşleri). Öncesinde panelden `ogrenciler.csv` ve `kayitlar.csv` indirilir; öğrenci dosyası `firmware/data/`'ya konur. Şablonlar sensörde kalır; liste ile sensör uyuşmalıdır.

### Faz 3: Ders
- ✅ Sıra her zaman: **flash belleğe yaz → geri bildirim.**
- ⛔ Okutma akışında `delay()` yok.
- ✅ OLED'de Türkçe harfler U8g2 fontuyla doğru görünür (Faz 1'de doğrulanan font).
- ✅ Her okutmada OLED'de öğrencinin adı soyadı, numarası, yoklama durumu ve saati görünür.

### Faz 4: Panel ve alıcı
- ✅ Laptop `Yoklama-D1` ağına bağlanır, `http://192.168.4.1` açılır (Wi-Fi şifresi `ayarlar.json`'da).
- ✅ Alıcı kayıtları kaldığı yerden çeker; aynı kayıt iki kez gelirse tek satır olur.
- ✅ Excel dosyası açıkken (Windows kilitler) kayıt kaybolmaz; dosya kapanınca güncellenir.
- ⛔ Güç: zayıf kablo/adaptörde Wi-Fi açıkken cihaz yeniden başlayabilir ("Brownout"); kaliteli kablo ve en az 1 A adaptör, gerekirse C1/C2 (`DEVRE_YAPISI.md` §4.8).
- ✅ Panelden "Saati eşitle" çalışır.

### Faz 5: Sınav
- ✅ Oturma testleri: salon dolu, uygun koltuk yok, tekrar okutma, 25 öğrencide 0 çakışma, önceki sınav eşleri.
- ✅ Yeniden başlatmada koltuklar korunur.

### Faz 6: Lehim, kutu, rapor
- ⛔ ESP32 doğrudan lehimlenmez, dişi header soketine takılır. Lehim sonrası **modüller takılmadan** 3V3–GND ve VIN–GND kısa devre kontrolü.
- ✅ 2 saat çalışma testi; tüm testler `docs/test_sonuclari.md`'ye.

### Demo günü
- ✅ Yedek ESP32 hazır; öğrenci listesi ve dersler yüklü; RTC saati doğru; laptop cihaz ağına bağlı ve alıcı çalışıyor.
- ✅ 3–4 kayıtlı öğrenci ve kısa süreli (ör. 20 dk) bir demo dersi tanımlı.

---

## 10. Testler (özet)

Ayrıntılı adımlar `TESTLER.md`'dedir.

| # | Senaryo | Beklenen |
|---|---|---|
| T1 | Ders başlatılır; öğrenci 3. dakikada okutur | Yeşil, ZAMANINDA, monitörde ≤ 3 sn |
| T2 | Aynı öğrenci 1 dk sonra tekrar | "Zaten kaydınız var", yeni kayıt yok |
| T3 | 12. ve 16. dakikada okutma | GEÇ / "Yoklama kapandı" |
| T4 | Ders ortasında çıkış (kalış %40) | ERKEN ÇIKIŞ; kapanışta DEVAMSIZ |
| T5 | Kayıtsız parmak | Kırmızı, "Tanınmadı" |
| T6 | Derse kayıtlı olmayan öğrenci | "Bu derse kayıtlı değilsiniz" |
| T7 | Oturum kapanışı | Gelmeyen ve çıkış okutmayan DEVAMSIZ; Excel Özet doğru |
| T8 | Laptop kapalıyken 10 okutma, sonra açılır | 10'u da Excel'de, çift satır yok |
| T9 | Sınav, gerçek parmakla okutan öğrenciler | Komşu çakışması 0; aynı koltuğa iki kişi yok |
| T10 | Sınavda tekrar okutma | Aynı koltuk gösterilir; sonraki okutma TESLİM |
| T11 | Önceki sınavda masa eşi olan iki öğrenci | Yeni sınavda komşu olmazlar |
| T12 | Sınav ortasında yeniden başlatma | Koltuklar ve kayıtlar korunur |
| T13 | Panelden öğrenci kaydı; aynı parmakla ikinci kayıt | İlki başarılı, ikincisi reddedilir |
| T14 | Okutma → geri bildirim (20 ölçüm) | Ortalama < 1,5 sn |
| T15 | 2 saat kesintisiz çalışma | Donma ve yeniden başlama yok |
| T16 | Panel işlevleri (ders ekle/sil, öğrenci sil, CSV indir) | Hepsi çalışır |
| T17 | Cihazın Wi-Fi ağına bağlanma | Panel açılır, alıcı kayıt çeker |
| T18 | "Saati eşitle"; USB çekilip takılır | Saat doğru kalır |

---

## 11. Dosya haritası

| Dosya | İçerik |
|---|---|
| `PROJE.md` | Bu dosya |
| `DEVRE_YAPISI.md`, `DEVRE.png` | Devre: pinler, bağlantılar, güvenlik, breadboard ve lehim adımları |
| `SISTEM_MIMARISI.md` | Kodun nasıl yazılacağı |
| `TESTLER.md`, `TESTLER.pdf` | Testlerin ayrıntısı ve adımları |
| `REHBER.md`, `PROJE_REHBERI.pdf` | Ekip için resimli özet rehber |
| `EKLENECEK_SONRA.md` | Şu an yapılmayacak, ileride eklenebilecek özellikler |
| `CLAUDE.md`, `ILERLEME.md` | Yapay zekâ çalışma kuralları ve nerede kalındığı |
| `araclar/` | Şema, şekil, PDF ve test verisi üreten betikler |
| `test_verileri/ornek/` | Sentetik test verisi |
