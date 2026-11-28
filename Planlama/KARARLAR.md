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
| Y13 | Okutma öncesi | Ders yoklamasında başlangıçtan önceki okutma da "Geldi" sayılır (oturum açıksa) |

## İş kuralları (kullanıcının sistemi)
| # | Konu | Karar |
|---|---|---|
| R1 | Kayıt Modu | Önce dersin listesi (numara;ad;soyad) yüklenir. Cihaz listeyi **sırayla** dolaşır: OLED "Sıradaki: Ad Soyad – parmağınızı okutun", 2 okutma → şablon → sonraki öğrenci. Parmak sensörde zaten varsa aynı şablon ID kullanılır, öğrenci yalnız o dersin listesine eklenir |
| R2 | Dosya adları | Ders koduna göre klasör: `/<DERS>/ogrenciler.csv`, `/<DERS>/yoklama_<tarih>.csv`, `/<DERS>/sinav_<tarih>.csv` (+ sınav oturma geçmişi) |
| R3 | Eşleşme geri bildirimi | Eşleşme → OLED'de öğrenci bilgisi + yeşil LED. Eşleşme yok → OLED hata mesajı + kırmızı LED yanıp söner + buzzer öter |
| R4 | Ders Yoklama Modu | Siteden ders seçilir, **başlangıç saati girilir**. 0–15 dk **Geldi** (0 devamsızlık), 15–30 dk **Geç Geldi** (0,5), 30 dk sonra giriş kapalı; hiç gelmeyen **Gelmedi** (1). Çıkış okutması yok. Tablo ESP32'de güncellenir + siteye canlı gönderilir |
| R5 | Sınav Modu | Siteden ders + başlangıç saati + salon (satır × sütun, **tek kişilik koltuk**). Giriş penceresi: başlangıçtan **15 dk önce → 5 dk sonra**. Okutma = yoklama + koltuk ataması |
| R6 | Oturma kuralı | İlk sınav: rastgele. Sonraki sınavlarda: **o dersin önceki tüm sınavlarında** sağ/sol/ön/arka komşu olmuş iki öğrenci yeniden sağ/sol/ön/arka komşu yapılmaz. Uygun koltuk yoksa en az çakışan koltuk seçilir. Numara farkı ve proje grubu kuralı **yok** |
| R6b | Oturma yöntemi | Sınav başlatılınca derse kayıtlı herkes için **plan** (rastgele başlangıç + yerel arama, en çok 3000 adım; çakışma 0 hedef, olmazsa en az çakışma). Öğrenci okutunca plandaki koltuk verilir; gelmeyenin koltuğu boş kalır. Anlık yöntem (okutma anında seçim) tam dolu salonda zayıf kaldığı için yalnız yedek (Adım 6a raporu) |
| R7 | Mod/dosya | Her dersin hem Ders Yoklama hem Sınav modu var; dosyalar ders adına göre |
| R8 | Saat | Otomatik oturum yok; oturumu site başlatır (başlangıç saati elle girilir) |
| R9 | Kapsam | Okul projesi: temel akış sağlam; uç durum dallanmaları yok |
