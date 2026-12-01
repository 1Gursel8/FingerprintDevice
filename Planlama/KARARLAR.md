# KARARLAR (kesinleşti: 2026-11-28)

> **Esas olan bu dosyadır.** `yeniKonusma/` belgelerindeki iş kuralları (10/15 dk, çıkış okutması, %70 kalış,
> sabit 6×4×2 salon, numara farkı / proje grubu kuralı, ESP32 içi HTML panel, Flask alıcı, Windows notları) **geçersizdir**.
> `yeniKonusma/` belgeleri yalnızca donanım (pinler, bağlantılar, güvenlik kuralları) ve genel fikir için kaynaktır.

## Teknik kararlar
| # | Konu | Karar |
|---|---|---|
| Y1 | ESP32 dili | C++ (Arduino-ESP32 çatısı, PlatformIO, `espressif32` 6.x). İş kuralları saf C++ (Arduino.h yok) → Mac'te `pio test -e native` |
| Y2 | Geliştirme bilgisayarı | MacBook Air, macOS 15.1, Apple Silicon. Site için Python 3.12 sanal ortamı (sistem Python 3.15 Streamlit'e uymayabilir) |
| Y3 | Haberleşme | Wi-Fi: ESP32 kendi ağını açar (AP `Yoklama-D1`, `192.168.4.1`), JSON HTTP API. Bluetooth kullanılmaz |
| Y4 | Site | Mac'te Python + Streamlit; ESP32 yalnız JSON API sunar. Tablolar Excel ve CSV olarak indirilebilir |
| Y5 | Parmak izi | AS608 şablonları kendi flash'ında saklar ve kendisi arar (`fingerSearch` → ID + skor). ESP32 "şablon ID → öğrenci" eşlemesini ve ders dosyalarını LittleFS'te tutar |
| Y6 | Simülasyon | `SensorArayuzu`: gerçek AS608 + sahte sensör. Saf C++ mantık Mac'te native test; uçtan uca Python sanal cihaz (127.0.0.1) |
| Y7 | Pinler | `yeniKonusma/DEVRE_YAPISI.md` §3 (değişmedi) |
| Y8 | Kod yapısı | Tüm mantık `Kodlar/firmware/lib/cekirdek/` (saf C++ + ArduinoJson). Donanıma arayüzlerle bağlanır: `ISensor`, `IGeriBildirim`, `IDepo`. ESP32'de gerçek sınıflar (`src/donanim/`), Mac'te sahte sınıflar |
| Y9 | Web sunucusu (ESP32) | Arduino'nun yerleşik senkron `WebServer`'ı, `loop()` içinde `handleClient()`. Böylece her şey tek iş parçacığında: kilit/kuyruk gerekmez |
| Y10 | Simülasyon | `pio run -e sim` → Mac'te çalışan **sanal ESP32** (aynı çekirdek + sahte sensör + diske yazan depo + küçük HTTP sunucusu, 127.0.0.1:8080). Streamlit buna gerçek cihaz gibi bağlanır. Sanal cihaza özel komutlar: `sahte_okut`, `zaman_ilerlet` |
| Y11 | Seri port | Satır = API çağrısı (`GET /api/durum`, `POST /api/komut {...}`); `-D SAHTE_SENSOR` ile ESP32'de sensörsüz test (`parmak <n>`) |
| Y12 | Python | Proje kökünde `.venv` (Python 3.13): streamlit, matplotlib, pandas, openpyxl, requests, reportlab |
| Y13 | Okutma öncesi | ~~Başlangıçtan önceki her okutma Geldi~~ → **değişti (V2):** yoklama başlangıçtan **en çok 15 dk önce** açılır; daha erken okutma "henüz açılmadı" (kayıt yazılmaz) |
| Y14 | Saat güvenliği (V2) | Saat < 2025-01-01 ise geçersiz: OLED son satırda "SAATİ EŞİTLEYİN" + sarı LED, sitede uyarı; yoklama/sınav başlatılamaz. RTC yoksa yedek saat 2000'den başlar |
| Y15 | Bellek (V2) | Olay günlüğü RAM'de en çok 120 olay; sınav geçmişi satır satır okunup doğrudan N×N bayt matrisine yazılır (string çifti kümesi yok) |
| Y16 | Olay numarası (V2) | Yeniden başlatmada 1'den başlar; `/api/durum` → `acilis` her açılışta değişir, istemci buna göre baştan çeker |
| Y17 | Devre (V4, 30.11.2026 devir teslim) | Yedek ESP32 (CP2102); tek breadboard; **butonlar kaldırıldı** (D14, D33 boş; "atla" siteden). DY50 sensör, kapasite 150, RX'te 1 kΩ. T-OUT parmak varken 0 ölçüldü; ana program T-OUT'u kullanmaz: `FP_TOUCH_VAR 0` (seviye de `LOW` yazıldı). RTC'ye pil **takılmaz** (R4 sökülmeden) |
| Y18 | Windows (V4) | Donanım çalışması Windows PC'de: `WindowsKurulum/WINDOWS_KURULUM.md`. Sanal cihaz Winsock ile Windows için de derlenebilir (çapraz derlendi, Windows'ta denenmedi) |

## İş kuralları (kullanıcının sistemi)
| # | Konu | Karar |
|---|---|---|
| R1 | Kayıt Modu | Önce dersin listesi (numara;ad;soyad) yüklenir. Cihaz listeyi **sırayla** dolaşır: OLED "Sıradaki: Ad Soyad – parmağınızı okutun", 2 okutma → şablon → sonraki öğrenci. Parmak sensörde zaten varsa aynı şablon ID kullanılır, öğrenci yalnız o dersin listesine eklenir |
| R2 | Dosya adları | Ders koduna göre klasör: `/<DERS>/ogrenciler.csv`, `/<DERS>/yoklama_<tarih>.csv`, `/<DERS>/sinav_<tarih>.csv` (+ sınav oturma geçmişi) |
| R3 | Eşleşme geri bildirimi | Eşleşme → OLED'de öğrenci bilgisi + yeşil LED. Eşleşme yok → OLED hata mesajı + kırmızı LED yanıp söner + buzzer öter |
| R4 | Ders Yoklama Modu | Siteden ders seçilir, **başlangıç saati girilir**. (V2: en erken −15 dk açılır) 0–15 dk **Geldi** (0 devamsızlık), 15–30 dk **Geç Geldi** (0,5), 30 dk sonra giriş kapalı; hiç gelmeyen **Gelmedi** (1). ~~Çıkış okutması yok~~ → **değişti (V4): R4d.** Tablo ESP32'de güncellenir + siteye canlı gönderilir |
| R5 | Sınav Modu | Siteden ders + başlangıç saati + salon (satır × sütun, **tek kişilik koltuk**). Giriş penceresi: başlangıçtan **15 dk önce → 5 dk sonra**. Okutma = yoklama + koltuk ataması |
| R6 | Oturma kuralı | İlk sınav: rastgele. Sonraki sınavlarda: **o dersin önceki tüm sınavlarında** sağ/sol/ön/arka komşu olmuş iki öğrenci yeniden sağ/sol/ön/arka komşu yapılmaz. Uygun koltuk yoksa en az çakışan koltuk seçilir. Numara farkı ve proje grubu kuralı **yok** |
| R6b | Oturma yöntemi | Sınav başlatılınca derse kayıtlı herkes için **plan** (rastgele başlangıç + yerel arama, en çok 3000 adım; çakışma 0 hedef, olmazsa en az çakışma). Öğrenci okutunca plandaki koltuk verilir; gelmeyenin koltuğu boş kalır. Anlık yöntem (okutma anında seçim) tam dolu salonda zayıf kaldığı için yalnız yedek (Adım 6a raporu) |
| R1b | Ortak öğrenci (V2) | Derse eklenirken başka derste parmağı kayıtlı öğrenci hemen aynı şablonla eşlenir; sitede "kayıtlı (ortak)". Aynı numara farklı isimle gelirse uyarı (eşleşme numarayla) |
| R1c | Sahipsiz şablon (V2) | Kayıtta sensörde bulunan ama tabloda sahibi olmayan şablon engellemez; yeni kayıt o numaranın üzerine yazılır. "Sensörü temizle" komutu (onay: EVET) tüm şablonları ve tabloyu siler |
| R1d | Silme (V2) | `ogrenci_sil`, `ders_sil` (yalnız BEKLEME modunda). Başka dersi kalmayan öğrencinin şablonu sensörden de silinir; ders silinince yoklama/sınav dosyaları korunur |
| R4b | Tekrar oturum (V2) | Aynı ders + aynı başlangıç saatiyle ikinci yoklama/sınav reddedilir (devamsızlık iki kez sayılmasın) |
| R4c | Başlatma aralığı (V3) | Başlangıç en fazla **30 dk sonrası** olabilir (ertesi güne yanlış başlatma yok). Süresi dolmuş başlangıç reddedilir: yoklamada başlangıçtan 30 dk, sınavda 5 dk geçmişse. Site ret sebebini sayfa yenilense de gösterir; yoklamada "X dk sonra açılacak" geri sayımı |
| R4d | Çıkış okutması (V4) | Siteden **başlangıç ve çıkış saati** girilir (DonanımV1; V4'te süre); arası **en az 50 dk**, en çok 300. Bu yalnız başlatma kuralıdır; site ve cihaz kontrol eder. 30. dakikada yalnız **giriş** kapanır. Çıkış okutması **bitişten 15 dk önce → 10 dk sonra**; ~~girişi olmayan çıkış okutamaz~~ → **değişti: R4f**. Devamsızlık (çıkış okuttu / okutmadı): Geldi **0 / 0,5**, Geç **0,5 / 1**, Gelmedi 1. Oturum bitişten **10 dk sonra** kendiliğinden kapanır |
| R4e | Erken bitirme (V4; **DonanımV1'de değişti**) | Sitede "Dersi erken bitir": en erken **30. dakikada** (giriş kapanınca; Geldi/Geç geldi ile karışmasın). Bitiş = o an; çıkış hemen açılır (zaten açıksa açık kalır), **15 dk sonra** oturum kapanır (ör. 30–45). Bu süre `/oturum.json`'a yazılır. Normal bitişte +10 dk değişmedi. "Oturumu bitir" ise çıkışları beklemeden kapatır; derste onay ister |
| R4f | Yalnız çıkış (DonanımV1) | Geldi/Geç geldi kaydı olmayıp çıkış süresinde okutan: durum `YALNIZ_CIKIS`, **0,5** devamsızlık. Giriş kapalı ve çıkış henüz açılmamışsa okutma kabul edilmez, ekranda çıkış saati yazar. `devamsizlik.csv` sonuna `yalniz_cikis` sütunu eklendi |
| R1e | Excel'den liste (V4) | Öğrenci listesi `.xlsx` (Numara, Ad, Soyad) ya da CSV olarak yüklenir. Örnekler: `WindowsKurulum/ornek_excel/` (10 kişi ve bunların içinden 5 kişi) |
| R5b | Koltuk yetersiz (V3) | Dersteki öğrenci sayısı > satır × sütun ise sınav **başlamaz** (cihaz reddeder, sitede düğme pasif) |
| R7 | Mod/dosya | Her dersin hem Ders Yoklama hem Sınav modu var; dosyalar ders adına göre |
| R8 | Saat | Otomatik oturum yok; oturumu site başlatır (başlangıç saati elle girilir) |
| R9 | Kapsam | Okul projesi: temel akış sağlam; uç durum dallanmaları yok |
