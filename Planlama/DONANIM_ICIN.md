# DONANIM İÇİN (Adım 10 — kartlar gelince)

> Adım 0–9 tamamen yazılımdır. Bu dosya, kartlar gelince yapılacak işleri toplar. Her adım ilerledikçe güncellenir.
> **Güvenlik:** `yeniKonusma/DEVRE_YAPISI.md` §0'daki beş kural (her şey 3V3; kablo takarken USB çıkar; AS608 renklerine güvenme;
> DS3231 şarj direnci sökülmeden pil yok; modülleri teker teker ekle + kısa devre ölçümü).

## Mac hazırlığı
- Kart USB ile takılınca: `ls /dev/cu.*` → `cu.usbserial-*` / `cu.wchusbserial*` / `cu.SLAB_USBtoUART` görünmeli.
  Görünmezse USB çipine göre sürücü: CP2102 → Silicon Labs VCP, CH340/CH9102 → WCH. Kablonun veri taşıdığından emin ol.
- Komutlar `Kodlar/firmware` klasöründe çalıştırılır. Yüklemeden önce seri monitör kapatılır.
- Mac `Yoklama-D1` ağına bağlanıp Python/Streamlit ilk kez `192.168.4.1`'e istek atınca macOS **Yerel Ağ** izni sorar → izin ver
  (yanlışlıkla reddedilirse: Ayarlar → Gizlilik ve Güvenlik → Yerel Ağ → Terminal / VS Code).

## 1) Modül test programları (sırayla, DEVRE_YAPISI.md §6.2)
| Sıra | Komut | Ne gözlenir | Ölçülüp yazılacak |
|---|---|---|---|
| 1 | `pio run -e ornek_01_blink -t upload` → `pio device monitor` | Kart LED'i yanıp söner, sayaç | 3V3 ≈ 3,3 V, VIN ≈ 5 V |
| 2 | `pio run -e ornek_02_i2c_tarama -t upload` | 0x3C, 0x57, 0x68 | Adresler (0x3D çıkarsa config.h) |
| 3 | `pio run -e ornek_03_oled -t upload` | Türkçe harfler ve büyük "C4" | Harfler doğru mu |
| 4 | `pio run -e ornek_04_rgb_led -t upload` | kırmızı, yeşil, mavi, sarı, sönük mavi | Renk sırası doğru mu, parlaklık |
| 5 | `pio run -e ornek_05_buzzer -t upload` | İlk 3 sn sessiz, sonra bip desenleri | Aktif seviye (ses ters ise `BUZZER_AKTIF_SEVIYE`) |
| 6 | `pio run -e ornek_06_butonlar -t upload` | BTN1/BTN2 basıldı/bırakıldı | 10 basış = 10 olay |
| 7 | `pio run -e ornek_07_rtc -t upload` | Her saniye saat; `2026-12-04 13:00` yazınca ayarlanır | Saat korunuyor mu |
| 8 | `pio run -e ornek_08_as608 -t upload` | "AS608 bulundu"; `k 1` kaydet, `a` ara, `t` TOUCH | Kapasite, TOUCH seviyesi, arama süresi |

Ölçümler `yeniKonusma/DEVRE_YAPISI.md` §8 tablosuna yazılır; config.h'den farklıysa config.h güncellenir.

> ⚠ **TOUCH pini:** Ana program parmağı varsayılan olarak AS608'in TOUCH/WAK çıkışından (GPIO27) algılar (`config.h`:
> `FP_TOUCH_VAR 1`). Sensörde TOUCH pini **yoksa** ya da bağlanmadıysa cihaz parmağı **hiç algılamaz**. Bu durumda
> `config.h`'de `#define FP_TOUCH_VAR 0` yapılır (100 ms'de bir görüntü denemesiyle algılanır). `ornek_08_as608`'de
> `t` komutu parmak koyup kaldırırken TOUCH'ın 1/0 değiştiğini göstermelidir; göstermiyorsa 0 yapın. Ters çalışıyorsa
> (parmak yokken 1) `FP_TOUCH_AKTIF_SEVIYE`'yi `LOW` yapın.
> ⚠ **Saat:** RTC'ye pil takılmadıysa her elektrik kesintisinde saat 2000'e döner; cihaz ve site "Saati eşitle" uyarısı
> verir, eşitlenmeden yoklama/sınav başlatılamaz.
> Bellek: seri porttan `durum` komutu `bos_bellek` yazar; Wi-Fi açık, sınav sırasında 60 KB'ın altına düşmemeli.

## 2) Ana firmware
- `pio run -e esp32_sahte -t upload`: sensörsüz deneme. Seri monitörden (`pio device monitor`):
  `{"komut":"ders_ekle","kod":"DEMO","ad":"Demo","ogrenciler":[{"numara":"99011001","ad":"Ahmet","soyad":"Yılmaz"}]}`,
  `{"komut":"kayit_baslat","ders":"DEMO"}` → `parmak 1001` / `kaldir` (iki kez) → `GET /api/durum`.
- `pio run -e esp32dev -t upload`: gerçek sistem. Açılışta seri portta "Wi-Fi: Yoklama-D1 -> http://192.168.4.1/api/durum".
- Saat: `{"komut":"saat_ayarla","zaman":"2026-12-04 13:00"}` (site de "Saati eşitle" ile yapar).

## 3) Wi-Fi ve site
- Mac → Wi-Fi → `Yoklama-D1` (şifre `config.h`: `yoklama123`). Tarayıcıda `http://192.168.4.1/api/durum` JSON göstermeli.
- macOS "Yerel Ağ" izni sorarsa izin ver. Site: `Kodlar/site` → cihaz adresi `http://192.168.4.1`.
- Ölçülecek: okutma → sitede görünme (hedef ≤ 3 sn), 2 saat kesintisiz çalışma, Wi-Fi açıkken brownout olmaması.
