# Kararlar ve kurallar

Sistemin son hâlindeki kararlar ve kurallardır. Koddaki `Y3`, `R4` gibi kodlar bu tablolara karşılık gelir.

## Teknik kararlar

| # | Konu | Karar |
|---|---|---|
| Y1 | ESP32 dili | C++ (Arduino-ESP32, PlatformIO, `espressif32` 6.x). İş kuralları saf C++ ile yazıldığı için bilgisayarda da test edilir |
| Y2 | Site | Bilgisayarda Python ve Streamlit. ESP32 yalnız JSON API sunar. Tablolar Excel ve CSV olarak indirilir |
| Y3 | Haberleşme | ESP32 kendi Wi-Fi ağını açar (`Yoklama-D1`, `192.168.4.1`) ve HTTP üzerinden JSON ile haberleşir |
| Y4 | Parmak izi | Sensör şablonları kendi belleğinde saklar ve aramayı kendisi yapar. ESP32, şablon numarasını öğrenciyle eşler; dosyaları LittleFS'te tutar |
| Y5 | Pinler | [Devre/DEVRE.md](../Devre/DEVRE.md) §1 ve `config.h` |
| Y6 | Kod yapısı | İş mantığı `Kodlar/firmware/lib/cekirdek/` içindedir. Donanıma `ISensor`, `IGeriBildirim` ve `IDepo` arayüzleriyle bağlanır. ESP32'de gerçek, bilgisayarda sahte sınıflar kullanılır |
| Y7 | Sanal cihaz | `pio run -e sim` bilgisayarda çalışan bir sanal ESP32 üretir. Aynı çekirdeği sahte sensörle çalıştırır; site ona gerçek cihaz gibi bağlanır |
| Y8 | Seri port | API çağrıları seri porttan da yapılabilir. `esp32_sahte` ortamı kartı sensörsüz denemek içindir |
| Y9 | Web sunucusu | Senkron `WebServer`, `loop()` içinde çalışır. Bütün işlemler aynı döngüde olduğu için kilit gerekmez |
| Y10 | Saat güvenliği | Saat 2025'ten eskiyse geçersiz sayılır. Cihaz ve site uyarır; saat eşitlenmeden yoklama veya sınav başlamaz |
| Y11 | Bellek | Olay günlüğünde en çok 120 olay tutulur. Sınav geçmişi satır satır okunup N×N'lik matrise yazılır |
| Y12 | Olay numarası | Yeniden başlatmada 1'den başlar. `acilis` değeri değişince site olayları baştan alır |
| Y13 | Parmağın algılanması | Sensörün T-OUT çıkışı kullanılmaz (`FP_TOUCH_VAR 0`). Parmak, 100 ms aralıklarla görüntü istenerek algılanır |

## Kurallar

| # | Konu | Kural |
|---|---|---|
| R1 | Kayıt Modu | Öğrenciler listedeki sırayla, parmağını iki kez okutarak kaydedilir. Parmağı sensörde kayıtlı öğrenciye aynı şablon numarası verilir |
| R1b | Ortak öğrenci | Başka derste kayıtlı öğrenci yeniden parmak okutmaz. Eşleşme numarayla yapılır; aynı numara farklı isimle gelirse uyarı verilir |
| R1c | Sahipsiz şablon | Tabloda sahibi olmayan şablon kaydı engellemez, üzerine yazılır. "Sensörü temizle" bütün şablonları siler ve onay ister |
| R1d | Silme | Yalnız bekleme modunda yapılır. Başka dersi kalmayan öğrencinin şablonu da silinir; yoklama ve sınav dosyaları korunur |
| R1e | Öğrenci listesi | Excel (`.xlsx`: Numara, Ad, Soyad) veya CSV olarak yüklenir |
| R2 | Dosyalar | Her dersin klasörü vardır: `/<DERS>/ogrenciler.csv`, `yoklama_<tarih>.csv`, `sinav_<tarih>.csv`, `devamsizlik.csv`, `sinav_gecmisi.csv` |
| R3 | Geri bildirim | Eşleşme varsa öğrenci bilgisi ve yeşil LED. Eşleşme yoksa hata mesajı, yanıp sönen kırmızı LED ve alarm |
| R4 | Derse giriş | Başlangıçtan 15 dk önce açılır. İlk 15 dk **Geldi**, 15 ile 30. dk arası **Geç geldi**. 30. dakikada giriş kapanır ve okutmayanlar **Gelmedi** olur |
| R4b | Tekrar oturum | Aynı ders ve başlangıç saatiyle ikinci yoklama veya sınav başlatılamaz |
| R4c | Başlatma zamanı | Başlangıç en çok 30 dk sonrası olabilir. Giriş süresi dolmuş bir oturum başlatılamaz |
| R4d | Ders süresi ve çıkış | Siteden başlangıç ve çıkış saati girilir. Arası 50 ile 300 dk olmalıdır; site ve cihaz ayrı ayrı kontrol eder. Çıkış okutması bitişten 15 dk önce açılır, 10 dk sonra kapanır ve oturum biter |
| R4e | Erken bitirme | En erken 30. dakikada yapılır. Çıkış okutması hemen açılır (açıksa açık kalır), 15 dk sonra oturum biter. "Oturumu bitir" ise çıkışları beklemeden kapatır ve onay ister |
| R4f | Devamsızlık | Aşağıdaki tablo. Girişi olmayıp çıkış okutan öğrencinin durumu `YALNIZ_CIKIS` olur |
| R5 | Sınav | Satır ve sütun sayısı siteden girilir. Giriş, başlangıçtan 15 dk önce açılır ve 5 dk sonra kapanır. Okutan öğrenciye planlanan koltuk verilir |
| R5b | Koltuk sayısı | Öğrenci sayısı koltuk sayısından fazlaysa sınav başlamaz |
| R6 | Oturma kuralı | Aynı dersin önceki sınavlarında sağ, sol, ön veya arka komşu olmuş öğrenciler yeniden yan yana getirilmez. Bu mümkün değilse çakışması en az olan plan seçilir |
| R6b | Oturma planı | Sınav başlarken rastgele yerleşimle başlanır, çakışmalar en çok 3000 adımda azaltılır. Gelmeyen öğrencinin koltuğu boş kalır |
| R7 | Modlar | Her dersin hem yoklama hem sınav modu vardır. Aynı anda tek mod açık olur |
| R8 | Kesinti | Açık ders veya sınav `/oturum.json` dosyasına yazılır. Cihaz yeniden açılınca oturum devam eder |

**Ders başına devamsızlık (R4f)**

| Giriş | Çıkış okuttu | Çıkış okutmadı |
|---|---|---|
| Geldi | 0 | 0,5 |
| Geç geldi | 0,5 | 1 |
| Giriş yok | 0,5 | 1 |
