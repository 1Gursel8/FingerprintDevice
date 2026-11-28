> ⚠ GEÇERSİZ — ESKİ PLAN. Güncel kararlar `Planlama/KARARLAR.md`; bkz. `_GECERSIZ_OKU_BENI.md`.

# TESTLER: Hedefleri ve kararları gösteren test planı

> **Amaç:** `PROJE.md`'deki hedeflerin ve `SISTEM_MIMARISI.md` §1'deki kararların çalıştığını gösteren testleri ve her testin nasıl yapılacağını adım adım anlatmak; hangi test verisini yapay zekânın üretebileceğini, hangisini ekibin yapması gerektiğini ayırmak.
> Kural değerlerinde `SISTEM_MIMARISI.md` esastır. Sonuçlar `docs/test_sonuclari.md`'ye yazılır (§4). `TESTLER.pdf` bu dosyadan `araclar/md_pdf.py` ile üretilir.

## İçindekiler
1. [Test katmanları](#1-test-katmanları)
2. [Hedef ve karar → test](#2-hedef-ve-karar--test)
3. [Test verisi: yapay zekâ ne üretir, ekip ne yapar](#3-test-verisi)
4. [Sonuçların kaydı](#4-sonuçların-kaydı)
5. [B: Bilgisayarda birim testleri](#5-b-bilgisayarda-birim-testleri)
6. [A: Python alıcı testleri](#6-a-python-alıcı-testleri)
7. [C: Cihaz testleri (sensörsüz)](#7-c-cihaz-testleri-sensörsüz)
8. [D: Donanım modül testleri](#8-d-donanım-modül-testleri)
9. [T: Sistem testleri](#9-t-sistem-testleri)
10. [Hangi test hangi fazda](#10-hangi-test-hangi-fazda)

---

## 1. Test katmanları

| Katman | Kimlik | Nerede | Kim | Donanım |
|---|---|---|---|---|
| Birim | B01–B06 | Bilgisayar, `pio test -e native` | Yapay zekâ veya ekip | Gerekmez |
| Alıcı | A01–A05 | Bilgisayar, `pytest` + sahte cihaz | Yapay zekâ veya ekip | Gerekmez |
| Cihaz (sensörsüz) | C01–C03 | ESP32 + seri port (`okut <id>`) | Ekip | ESP32; OLED, LED ve buzzer bağlıysa geri bildirim de gözlenir |
| Donanım | D01–D09 | Breadboard, Faz 1 test programları | Ekip | Evet |
| Sistem | T1–T18 | Tam cihaz + laptop + gerçek parmak | Ekip | Evet |

En çok test en ucuz katmandadır: B ve A saniyeler içinde, donanımsız, tekrar tekrar çalışır. T testleri azdır ama demo ve rapor bunlardan çıkar.

![Test katmanları: en çok test en ucuz katmanda](sekiller/test_katmanlari.png)

---

## 2. Hedef ve karar → test

| Hedef | Testler |
|---|---|
| H1 Parmak iziyle tanıma; numara, ad-soyad, saat | D07, C01, T1, T5, T14 |
| H2 Web panelinden kayıt | T13, T16 |
| H3 Ders: zamanında/geç/devamsız, erken çıkan devamsız | B01, B02, C02, T1–T4, T6, T7 |
| H4 Sınav: kurallı rastgele oturma | B03–B06, C03, T9–T12 |
| H5 Ekran, LED, buzzer | D02, D04, D06, T1–T6 |
| H6 Wi-Fi → Excel + canlı liste | A01–A05, T1, T7, T8 |

| Karar | Testler | Karar | Testler |
|---|---|---|---|
| K1 Cihazın kendi Wi-Fi ağı | T17 | K8 Oturma kuralı | B04, B05, B06, T9, T11 |
| K2 Site cihazda | T16, T17 | K9 Öğrenci kaydı | T13 |
| K3 Alıcı kayıtları çeker | A01, A02, T8 | K10 Flash bellekte dosyalar | T12 |
| K4 Hoca başlatır, süre + 15'te kapanır | C02, T7 | K11 Saat ve "Saati eşitle" | D03, T18 |
| K5 Ders kuralları | B01, B02, T1–T4, T7 | K12 Durum makinesi + saf C++ | B01–B06, T14, T15 |
| K6 Sınav kuralları | B03, T10 | K13 Platform | Faz 0 derlemesi, D04 |
| K7 Sabit salon 6×4×2 | B04, T9 | K14 Türkçe OLED | D02 |

---

## 3. Test verisi

### 3.1 Yapay zekânın üretebildikleri
Hepsi **uydurma** veridir; gerçek öğrenci bilgisi kullanılmaz. Numaralar gerçek bir öğrenciyle çakışmasın diye **99011xxx** aralığındadır.

| Ne | Nasıl | Durum |
|---|---|---|
| 25 kişilik öğrenci listesi (3 proje grubu, 2 kişi başka derste) | `araclar/test_verisi_uret.py` → `ogrenciler.csv` | Hazır |
| Ders listesi (TEST101 100 dk, DEMO 20 dk, BASKA101) | aynı betik → `dersler.csv` | Hazır |
| Önceki sınav eşleri (5 çift) | aynı betik → `yanyana.csv` | Hazır |
| Test ayarları (sahte Wi-Fi şifresi) | aynı betik → `ayarlar.json` | Hazır |
| Örnek çıktı | `test_verileri/ornek/` | Hazır |
| Birim testleri (B01–B06) | `firmware/test/` | Faz 2'de yapay zekâ yazar |
| Alıcı testleri ve sahte cihaz | `receiver/tests/`, `tools/sahte_cihaz.py` | Faz 4'te yapay zekâ yazar |

Betik: `python araclar/test_verisi_uret.py --cikti test_verileri/bugun` (yalnız boş öğrenci listesi için `--ogrencisiz`). Dosyalar `firmware/data/`'ya kopyalanıp **uploadfs** ile cihaza yüklenir.

> ⚠ `uploadfs` cihazdaki tüm dosyaları siler. Sentetik öğrenci listesindeki şablon numaraları (1–25) sensörde gerçek parmağa karşılık gelmez: bu liste yalnız **sensörsüz C testleri** içindir. Gerçek parmak testlerinde (D07, T) öğrenciler panelden kaydedilir; C testlerine geçmeden önce gerçek liste panelden indirilir, sonra geri yüklenir.
> Test bitince repodaki varsayılan dosyalar geri alınır: `git checkout -- firmware/data/ogrenciler.csv firmware/data/dersler.csv firmware/data/yanyana.csv`.

### 3.2 Ekibin yapması gerekenler
| Ne | Neden |
|---|---|
| Firmware ve dosyaları ESP32'ye yüklemek | Yapay zekânın donanıma erişimi yok |
| Gerçek parmak izi kaydı ve okutma | Fiziksel parmak gerekir |
| Ölçüm ve gözlem (multimetre, LED rengi, bip, OLED) | Yapay zekâ göremez, duyamaz |
| Laptopu cihazın Wi-Fi ağına bağlamak, Excel'i açık tutma testi | Masaüstü ve ağ işlemi |
| Süre ölçümü ve 2 saatlik çalışma | Gerçek zamanlı gözlem |
| Geçti/kaldı kararını yazmak, fotoğraf ve video | Sonucu yalnız ekip görür |

### 3.3 Gerçek parmak izi (kişisel veri)
- Parmak izi şablonu **biyometrik kişisel veridir**. Testlere yalnız ekip üyeleri ve **açık rızası alınmış** gönüllüler katılır; gönüllüye sahte ad verilir (ör. "Gönüllü 1"), numara olarak test numaraları (`99011001…`) kullanılır.
- AS608 parmak izinin görüntüsünü değil şablonunu kendi içinde saklar. Test bitince şablonlar panelden silinir; Excel ve kayıt dosyalarındaki gönüllü bilgileri silinir. **Hiçbiri commit edilmez.**

---

## 4. Sonuçların kaydı

`docs/test_sonuclari.md` sütunları:

| Test | Tarih | Faz | Gözlenen / ölçülen | Beklenen | Geçti/Kaldı | Kanıt |
|---|---|---|---|---|---|---|
| T1 | 2026-11-22 | 4 | Yeşil, ZAMANINDA, monitörde 1,8 sn | ≤ 3 sn | Geçti | docs/kanit/T1.jpg |

- Seri port kaydı: `pio device monitor -f log2file`; dosya `docs/kanit/` altına test adıyla taşınır.
- Fotoğrafta OLED ve LED aynı karede görünür. Tekrar edilen test yeni satır olarak yazılır.

---

## 5. B: Bilgisayarda birim testleri

**Çalıştırma:** `cd firmware` → `pio test -e native`. Hepsi geçmeli. Zamanlar oturum başlangıcından bu yana **dakika** (`t`), ders süresi `sure = 100`.

### B01 Ders okutması [H3, K5]
| Öğrenci durumu | `t` | Beklenen |
|---|---|---|
| Giriş yok | 0 | GİRİŞ / ZAMANINDA |
| Giriş yok | 9 | GİRİŞ / ZAMANINDA |
| Giriş yok | 10 | GİRİŞ / GEÇ |
| Giriş yok | 14 | GİRİŞ / GEÇ |
| Giriş yok | 15 | RED / KAPANDI |
| Giriş 3 | 7 | BİLGİ / ZATEN_KAYITLI (4 dk) |
| Giriş 3 | 8 | ÇIKIŞ / ERKEN_CIKIS (kalış 5) |
| Giriş 3 | 43 | ÇIKIŞ / ERKEN_CIKIS (kalış 40) |
| Giriş 3 | 72 | ÇIKIŞ / ERKEN_CIKIS (kalış 69) |
| Giriş 3 | 73 | ÇIKIŞ / KATILDI (kalış 70 = %70, sınır) |
| Giriş 3 | 110 | ÇIKIŞ / KATILDI (kalış = 100 − 3 = 97; bitişten sonrası sayılmaz) |
| Giriş ve çıkış var | 50 | BİLGİ / TAMAMLANDI |

### B02 Ders sonucu [H3, K5]
| Durum | Beklenen sonuç |
|---|---|
| Hiç giriş yok | DEVAMSIZ |
| Giriş var, çıkış yok | DEVAMSIZ |
| Çıkış ERKEN_CIKIS | DEVAMSIZ |
| Giriş ZAMANINDA, çıkış KATILDI | ZAMANINDA |
| Giriş GEÇ, çıkış KATILDI | GEÇ |

### B03 Sınav okutması ve sonucu [H4, K6]
| Öğrenci durumu | `t` | Beklenen |
|---|---|---|
| Giriş yok | 14 | GİRİŞ / SINAVA_GIRDI |
| Giriş yok | 15 | RED / KAPANDI |
| Giriş 2 | 6 | BİLGİ / ZATEN_KAYITLI |
| Giriş 2 | 7 | ÇIKIŞ / TESLIM |
| Teslim var | 30 | BİLGİ / TAMAMLANDI |

Sonuç: giriş yok → DEVAMSIZ; giriş var, teslim yok → TESLIM_YOK; teslim var → SINAVA_GIRDI.

### B04 Koltuk adı ve komşular [K7, K8]
- `koltukAdi`: 0 → `A1-Sol`, 1 → `A1-Sag`, 7 → `A4-Sag`, 8 → `B1-Sol`, 47 → `F4-Sag`.
- `komsular` (dönüş sırası önemsizdir):
| Koltuk | Komşular |
|---|---|
| 0 (A1-Sol) | 1, 8 |
| 1 (A1-Sag) | 0, 2, 9 |
| 10 (B2-Sol) | 11, 9, 2, 18 |
| 47 (F4-Sag) | 46, 39 |

### B05 Çakışma ve atama [K8]
- `cakisir`: 99011001–99011003 (fark 2) → evet; 99011001–99011004 (fark 3) → hayır; aynı grup `P1` (99011001 ve 99011009) → evet; iki boş grup → grup yüzünden hayır; `{99011002, 99011007}` eski eşlerdeyse → evet.
- `koltukAta`:
  - 48 koltuk doluyken → `-1`.
  - Tüm boş koltuklar çakışıyorsa → çakışma sayısı en az olanlardan biri döner.
  - Komşusu çakışan koltuk, çakışmayan koltuk varken hiç seçilmez (aynı durumu 100 tohumla dene).
  - Aynı tohumla iki çalıştırma aynı sonucu verir.

### B06 25 öğrenci istatistiği [H4, K8]
- 48 koltuk, numaralar 99011001–99011025, gruplar `P1={01,05,09}`, `P2={12,16,20}`, `P3={03,14,22}`, eski eşler `{02,07}`, `{04,11}`, `{06,13}`, `{08,15}`, `{10,19}`.
- 1000 tohum × (sıralı geliş, rastgele geliş).
- **Kabul:** her çalıştırmada komşu çakışması **0**.

---

## 6. A: Python alıcı testleri

**Çalıştırma:** `cd receiver` → `.venv\Scripts\Activate.ps1` → `pytest -v tests`. Testler geçici klasör ve sahte cihaz kullanır.

| Kimlik | Ne | Nasıl | Beklenen |
|---|---|---|---|
| A01 | Kaldığı yerden çekme [K3] | Sahte cihazda 30 kayıt; alıcı 10'unu çeker, durdurulur, yeniden başlatılır | Kalan 20 kayıt gelir; `son_no` = 30; jsonl'de 30 satır |
| A02 | Tekrar gelen kayıt | Aynı `no` iki kez gelir | Tek satır |
| A03 | Excel içeriği [H6] | Bir ders oturumunun kayıtları + SONUÇ kayıtları | `Kayitlar` ve `Ozet` sayfaları doğru; durumlar renkli |
| A04 | Excel kilitli | Excel kaydetme `PermissionError` verecek şekilde yamalanır, sonra yama kaldırılır | Kayıt jsonl'de; canlı sayfada uyarı; yama kalkınca Excel üretilir |
| A05 | Cihaz yok | Sahte cihaz kapalı | Alıcı çökmez; canlı sayfada "Cihaza bağlı değil" |

**Elle uçtan uca (sahte cihazla):** bir terminalde `python tools/sahte_cihaz.py`, diğerinde `python app.py --cihaz http://127.0.0.1:8080`; tarayıcıda `http://127.0.0.1:5050`. Sahte cihaza eklenen kayıtlar 1–2 sn içinde canlı listede ve Excel'de görünmeli.

---

## 7. C: Cihaz testleri (sensörsüz)

**Ortam:** ESP32 (sensör bağlı olmasa da olur; cihaz HATA ekranı gösterir ama `okut` komutları işlenir). Sentetik veri `uploadfs` ile yüklü. Seri monitör açık. Saat ileri alınarak zaman sınırları denenir; **bir oturumda saat geri alınmaz**.

### C01 Okutmadan kayda [H1]
1. `saat 2026-11-20 13:00` → `ders TEST101`.
2. `okut 4` → `kayitlar 3` → `bitir`.

**Beklenen:** Seri portta `GIRIS ZAMANINDA 99011004`; `kayitlar` çıktısında satır; OLED'de "Zeynep Şahin / 99011004 / ZAMANINDA / 13:00".

### C02 Ders zamanları ve kapanış [H3, K4, K5]
1. `saat 2026-11-21 13:00` → `ders TEST101` (süre 100 dk).
2. `okut 1` (ZAMANINDA) → `saat … 13:12` → `okut 2` (GEÇ) → `saat … 13:16` → `okut 3` ("Yoklama kapandı").
3. `saat … 13:50` → `okut 1` (kalış 50 → ERKEN ÇIKIŞ).
4. `saat … 14:56` (bitiş 14:40 + 16) → `durum`.

**Beklenen:** 2–3. adımlardaki kararlar; 4. adımda oturum kapalı; `kayitlar 30` ile SONUÇ satırları: 1 → DEVAMSIZ (erken çıkış), 2 → DEVAMSIZ (çıkış yok), 3 ve diğer kayıtlılar → DEVAMSIZ.

### C03 Sınav koltukları (sensörsüz) [H4, K8]
1. `saat 2026-11-22 10:00` → `sinav TEST101` → `okut 1` … `okut 23` → `okut 24`.
2. Panelde salon ızgarasına bak (ya da `kayitlar 30` ile koltukları listele).

**Beklenen:** Her okutmada koltuk; komşular arasında numara farkı ≤ 2, aynı grup veya `yanyana.csv`'deki eş **yok** (tek tek kontrol); `okut 24` → "Bu derse kayıtlı değilsiniz".

---

## 8. D: Donanım modül testleri

Faz 1, breadboard, `DEVRE_YAPISI.md` §6.2 sırasıyla. **Her adımda: USB çıkar → bağla → ölç → USB tak.** Sonuçlar `DEVRE_YAPISI.md` §8'e de yazılır.

| Kimlik | Ne | Adımlar | Beklenen |
|---|---|---|---|
| D01 | ESP32 | Blink; 3V3 ve VIN ölç; modül ve USB çipi yazısını oku | 3V3 3,2–3,4 V; VIN 4,5–5,0 V; "WROOM-32" |
| D02 | OLED + Türkçe [K14] | I²C tarama; "ÇĞİÖŞÜ çğıöşü Zamanında Yılmaz" ve büyük `C2-Sol` | 0x3C; harfler doğru |
| D03 | RTC [K11] | Saat ayarla, oku; USB'yi 1 dk çek, tak, oku (yalnız şarj direnci sökülüp pil takıldıysa) | Saat korunur |
| D04 | RGB LED [K13] | Kırmızı, yeşil, mavi, sarı, sönük mavi | Renkler doğru |
| D05 | Butonlar | Basıldı/bırakıldı yazdır, hızlı 10 basış | 10 basış = 10 olay |
| D06 | Buzzer | I/O boşta gerilim; HIGH/LOW; kısa/uzun bip | Aktif seviye bulunur; açılışta sessiz |
| D07 | AS608 [H1] | `DEVRE_YAPISI.md` §6.3; `verifyPassword`, `getParameters`, 1 parmak kaydet/ara, TOUCH seviyesi | Şifre doğru; kapasite; parmak bulunur |
| D08 | I²C | Tarama | 0x3C, 0x57, 0x68 |
| D09 | Güç | Wi-Fi açık, panel açık, 5 dk sürekli okutma | Yeniden başlama (Brownout) yok |

---

## 9. T: Sistem testleri

**Ortam:** Tam cihaz; öğrenciler panelden gerçek parmakla kayıtlı (§3.3); laptop `Yoklama-D1` ağına bağlı, panel tarayıcıda, alıcı çalışıyor. Zaman sınırlarını beklemeden denemek için `DEMO` dersi (20 dk) kullanılabilir veya seri porttan `saat` ileri alınır.

**T1 Zamanında giriş [H1, H3, H5, H6]**
Panelden "TEST101 – Ders başlat". 3. dakikada bir öğrenci okutur; video çekilir.
**Beklenen:** Yeşil, kısa bip; OLED'de ad soyad, numara, `ZAMANINDA` ve saat; monitörde ≤ 3 sn; Excel'de satır.

**T2 Çift okutma [H3]**
Aynı öğrenci 1 dk sonra okutur. **Beklenen:** Sarı, "Zaten kaydınız var"; yeni satır yok.

**T3 Geç ve kapanmış yoklama [H3]**
12. dakikada bir öğrenci, 16. dakikada başka bir öğrenci okutur. **Beklenen:** Sarı + 2 bip "GEÇ"; kırmızı + uzun bip "Yoklama kapandı".

**T4 Erken çıkış [H3]**
3. dakikada giren öğrenci 43. dakikada okutur (kalış %40). **Beklenen:** Kırmızı, "Erken çıkış"; kapanışta DEVAMSIZ.

**T5 Tanınmayan parmak [H1]**
Kayıtlı olmayan parmak. **Beklenen:** Kırmızı + 2 kısa bip, "Tanınmadı"; kayıt yok.

**T6 Derse kayıtlı olmayan öğrenci [H3]**
Yalnız `BASKA101`'e kayıtlı öğrenci okutur. **Beklenen:** Sarı, "Bu derse kayıtlı değilsiniz"; kayıt RED / KAYITSIZ.

**T7 Kapanış ve Excel Özet [H3, H6, K4, K5]**
DEMO dersi (20 dk): bir öğrenci girip 15. dakikada çıkar (%75), biri girip çıkmaz, biri hiç gelmez. 35. dakikadan sonra (veya "Bitir") Excel'i aç.
**Beklenen:** Oturum kapanmış; Özet: ilki ZAMANINDA, diğer ikisi DEVAMSIZ.

**T8 Laptop kapalıyken kayıp yok [H6, K3]**
Alıcıyı kapat, 10 okutma yap, alıcıyı aç. **Beklenen:** 10'u da Excel'de, çift satır yok.

**T9 Sınav oturması [H4, K7, K8]**
"Sınav başlat"; mevcut kişiler okutur (25 kişilik ölçek C03 ve B06 ile gösterilir). **Beklenen:** OLED'de büyük puntoyla koltuk; panel ızgarasında komşular arasında numara farkı ≤ 2, aynı grup veya eski eş yok; aynı koltuğa iki kişi yok. Izgaranın ekran görüntüsü kanıttır.

**T10 Sınavda tekrar okutma ve teslim [H4, K6]**
Koltuk alan öğrenci 1 dk sonra okutur, 6 dk sonra tekrar okutur. **Beklenen:** Önce aynı koltuk + "Zaten kaydınız var", sonra TESLİM.

**T11 Önceki sınav eşleri [K8]**
Bir sınavda aynı masaya düşen iki öğrenci not edilir; sınav bitirilir; yeni sınavda ikisi de okutur. **Beklenen:** Komşu olmazlar.

**T12 Sınav ortasında yeniden başlatma [K10]**
Birkaç öğrenci koltuk almışken USB'yi çek, tak. **Beklenen:** Oturum sürer; öğrenciler aynı koltuğu görür; kayıt numaraları kaldığı yerden devam eder.

**T13 Panelden kayıt [H2, K9]**
Panelde "Yeni öğrenci" → iki okutma → tamam; sonra aynı parmakla başka numara kaydetmeyi dene; ayrıca bir kaydı BTN2 ile iptal et.
**Beklenen:** İlk kayıt listede ve parmak tanınıyor; ikinci kayıt "Bu parmak zaten … kayıtlı" ile reddedilir; iptalde liste değişmez.

**T14 Hız [H1, K12]**
20 okutmada parmak koyma anından ekrana kadar geçen süre (firmware seri porta `sure_ms=` yazar). **Beklenen:** Ortalama < 1,5 sn.

**T15 2 saat çalışma [K12]**
Cihaz kutulu, panel ve alıcı açık; 10 dk'da bir okutma; seri port kaydı. **Beklenen:** Yeniden başlama yok; boş bellek düşme eğiliminde değil.

**T16 Panel işlevleri [H2, K2]**
Panelden ders ekle ve sil; öğrenci sil (sonra o parmak "Tanınmadı"); CSV indir ve Excel'de aç. **Beklenen:** Hepsi çalışır; CSV'de Türkçe harfler doğru.

**T17 Wi-Fi ağı [K1, K2]**
Cihaz açılınca laptop ve telefon `Yoklama-D1` ağını görür; şifreyle bağlanır; `http://192.168.4.1` açılır. **Beklenen:** Panel açılır; alıcı kayıt çeker.

**T18 Saat [K11]**
RTC'yi seri porttan 10 dk ileri al → panelde "Saati eşitle". USB çekilip takılınca saat korunur. **Beklenen:** Saat laptopla aynı; kapalıyken de doğru kalır.

---

## 10. Hangi test hangi fazda

| Faz | Testler |
|---|---|
| 0 | Derleme, boş native test |
| 1 | D01–D09 |
| 2 | B01–B06 |
| 3 | C01, C02, T2–T6 (oturum seri porttan `ders`, öğrenciler `kaydet` ile; OLED, LED ve seri port gözlenir) |
| 4 | A01–A05, T1, T7, T8, T13, T16, T17, T18 |
| 5 | C03, T9–T12 |
| 6 | Tüm testlerin kutulu cihazda son turu, T14, T15 |
