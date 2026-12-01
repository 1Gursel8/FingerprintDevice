# ADIMLAR (onaylandı: 2026-11-28)

> Her adımdan sonra: kod → `Kodlar/`, testler → `Testler/`, tablolar/görseller → `Testler/Çıktılar/<No>_<İçerik>/`, sonra `DURUM.md` checkpoint.
> Kullanıcı onayı (2026-11-28): adımlar sırayla, her adım sonunda checkpoint koyup kendiliğinden sonrakine geçilir. Kurallar: `KARARLAR.md`.

| # | Adım | Durum |
|---|---|---|
| 0 | İskelet: PlatformIO projesi, config.h (pinler), sensör arayüzü + sahte sensör, native test ortamı; modül test programları | ✅ tamam (7/7 test, 11/11 derleme) |
| 1 | Parmak izi okuyucudan veri alma | ✅ tamam (8/8 test, 2500 sentetik okutma) |
| 2 | Kayıt Modu (derse göre sıralı kayıt, ders adıyla dosyalar) — R1, R2 | ✅ tamam (10/10 test, 8/8 dosya kontrolü × 20 tohum) |
| 3 | Hafızadaki parmak izleriyle karşılaştırma (AS608 arama + ID→öğrenci) | ✅ tamam (7/7 test, 200 okutma %100) |
| 4 | Sentetik veriyle karşılaştırma + OLED / yeşil LED / kırmızı LED + buzzer — R3 | ✅ tamam (7/7 test, 1600 okutma, geri bildirim %100) |
| 5 | Ders Yoklama Modu — R4 | ✅ tamam (7/7 test, 5 oturum simülasyonu 8/8 kontrol) |
| 6a | Oturma algoritması (saf C++), sentetik verili ayrıntılı rapor + her düzen için çakışma görselleri — R6 | ✅ tamam (13/13 test; 3200 sınav düzeni; plan A/B/C %100 çakışmasız) |
| 6b | Sınav Modu: −15/+5 dk pencere, okutmada koltuk, ders bazlı dosyalar — R5, R7 | ✅ tamam (6/6 test, 4 sınav simülasyonu 10/10 kontrol) |
| 7 | ESP32 ↔ Mac haberleşme altyapısı (Wi-Fi AP + JSON API) + sanal cihaz | ✅ tamam (6/6 C++, 8/8 pytest, okutma→site ≤1,4 sn) |
| 8 | Streamlit sitesi (canlı akış, mod seçimi, süreç/sonuç ekranları, Excel/CSV indirme) | ✅ tamam (pytest 20/20, senaryo 7/7) |
| 9 | Sistemin genel yapısını ve kod yapısını anlatan ayrıntılı **PDF doküman** | ✅ tamam (17 sayfa, 6/6 denetim) |
| 10 | **Donanım** (en son, kartlar gelince): modül test programları, karta yükleme, ölçümler, gerçek parmakla testler — `Planlama/DONANIM_ICIN.md`, Windows: `WindowsKurulum/WINDOWS_KURULUM.md` | sürüyor: devre kuruldu; V4 karta yüklenip denenecek |

> Adım 0–9 tamamen yazılım: donanım yok, her şey Mac'te sahte sensör / sanal cihazla test edilir.
