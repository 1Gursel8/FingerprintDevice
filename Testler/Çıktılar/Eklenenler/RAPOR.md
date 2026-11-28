# Eklenenler — Sürüm 2 (dal donanımsızV2)

Kontrol sırasında bulunan sorunlar ve kullanıcının onayladığı değişiklikler. Bırakılanlar: 12 (canlı veri çekmeli kaldı), 13 (dosya adında ders kodu), 17 (Wi-Fi şifresi şimdilik aynı).

## Maddeler ve testleri
| # | Sorun | Yapılan | Dosyalar | Testler | Durum |
|---|---|---|---|---|---|
| K1 | Koyu temada tablo yazısı okunmuyordu | Renkli satırlarda yazı rengi açıkça koyu | site/gorunum.py | test_koyu_temada_tablo_yazisi_koyu | GEÇTİ |
| K2 | Kayıt Modu "hemen bitiyor" görünümü | Kayıtsız öğrenci sayısı + "hepsi zaten kayıtlı" bilgisi | site/app.py | test_kayit_modu_baslat | GEÇTİ |
| 2 | Saat kaybı (RTC pilsiz) | Saat < 2025 → OLED + site uyarısı; yoklama/sınav başlatılamaz; yedek saat 2000 | cihaz.cpp, api.cpp, saat_rtc.cpp, app.py | test_gecersiz_saat_uyarisi, test_saat_gecersiz, test_saat_gecersiz_uyarisi | GEÇTİ |
| 3 | ESP32 belleği | Olay günlüğü 300→120; sınav geçmişi satır satır → N×N matris | oturma.cpp, sinav.cpp, arayuzler.h, littlefs_depo.cpp | test_plan_matris_esdeger, test_bellek_depo | GEÇTİ |
| 4 | TOUCH pini yoksa algılamama | DONANIM_ICIN.md'ye FP_TOUCH_VAR notu (+ saat, bellek notu) | Planlama/DONANIM_ICIN.md | — | BELGE |
| 5 | Sahipsiz şablon kaydı kilitliyordu | Üzerine yazılır; "Sensörü temizle" (onay EVET) | kayit_modu.cpp, cihaz.cpp, as608_sensor.cpp, app.py | test_sahipsiz_sablon_uzerine_yazilir, test_silme_ve_temizleme, test_sensor_temizle_onayli | GEÇTİ |
| 6 | Aynı numara farklı isim | Ders eklenirken uyarı listesi (sitede sarı kutu) | veri.cpp, cihaz.cpp, app.py | test_isim_uyarisi, test_ortak_ve_silme, test_ders_ekle_isim_uyarisi_ve_silme | GEÇTİ |
| 7 | Öğrenci / ders silme yoktu | ogrenci_sil, ders_sil; başka dersi yoksa parmak da silinir | veri.cpp, cihaz.cpp, app.py | test_silme_ve_temizleme, test_ortak_ve_silme, test_ders_ekle_isim_uyarisi_ve_silme | GEÇTİ |
| 8 | Ortak öğrenci "kayıtsız" görünüyordu | Ders eklenirken eşlenir; API/site "kayıtlı (ortak)" | veri.cpp, api.cpp, app.py | test_ortak_kayit_gorunumu, test_ikinci_ders_ortak_sablon | GEÇTİ |
| 9 | Ders öncesi okutmaya sınır yoktu | Yoklama başlangıçtan en erken 15 dk önce açılır | ders_yoklama.cpp | test_erken_okutma_siniri, test_erken_okutma_ve_tekrar_yoklama | GEÇTİ |
| 10 | Salon küçükse uyarı yoktu | Sitede anlık uyarı + sınav başlatma cevabında uyarı | sinav.cpp, cihaz.cpp, app.py | test_uyari_ve_tekrar, test_sinav_koltuk_yetersiz_uyarisi | GEÇTİ |
| 11 | Aynı oturum iki kez → devamsızlık iki kez | Aynı ders + başlangıçla ikinci yoklama/sınav reddedilir | cihaz.cpp | test_ayni_yoklama_tekrar, test_uyari_ve_tekrar, test_erken_okutma_ve_tekrar_yoklama | GEÇTİ |
| 14 | Sahte sensörde "yanlış kişi" yoktu | Yanlış eşleşme kayıtlı parmaklarda da; Adım 4 yeniden çalıştı | sahte_sensor.cpp | test_yanlis_kisi_modeli | GEÇTİ |
| 15 | Olay no yeniden başlatmada sıfırlanıyor | /api/durum → acilis; istemcide yeni_olaylar() | cihaz.cpp, api.cpp, cihaz_istemci.py | test_yeni_olaylar_ve_acilis, test_durum | GEÇTİ |
| 16 | 0.5 / 0,5 tutarsızlığı | Sitede tüm devamsızlıklar 0,5 biçiminde | app.py, gorunum.py | test_koyu_temada_tablo_yazisi_koyu | GEÇTİ |
| 18 | Koyu tema testlerde yoktu; PDF eski | Koyu tema testi + koyu ekran görüntüleri; PDF yeniden üretildi | test_site.py, dokuman_olustur.py | test_koyu_temada_tablo_yazisi_koyu | GEÇTİ |
| 19 | yeniKonusma eski planla çelişiyor | Klasöre _GECERSIZ_OKU_BENI.md + her belgeye uyarı satırı | yeniKonusma/ | — | BELGE |

![tablo](eklenenler_tablosu.png)

![testler](test_sayilari.png)

## Canlı deneme (sanal cihaz)
| Canlı deneme (sanal cihaz) | Cihazın cevabı |
|---|---|
| Madde 11: aynı yoklama ikinci kez | Bu ders için bu başlangıç saatiyle yoklama zaten alınmış |
| Madde 10: 30 öğrenci, 4×5 salonla sınav | Sınav: BLM4021 2026-12-04 14:00, plan çakışması 0 — UYARI: koltuk yetersiz, 10 öğrenci plana sığmadı |
| Madde 7: AAA100'den 99019001 silindi | Önce açık modu bitirin: SINAV |
| Madde 5: sensörü temizle (EVET) | Önce açık modu bitirin: SINAV |
| Sensördeki şablon sayısı (temizlik sonrası) | 40 |


## Cihaz ekranı: yeni durumlar
![oled](oled_yeni_ekranlar.png)

![zaman](zaman_kurallari.png)

## Site (koyu tema)
### K1 + 16 — koyu temada okunur tablo, devamsızlık 0,5
![](e_koyu_yoklama.png)
### K2 — Kayıt Modu bilgisi
![](e_kayit_bilgi.png)
### 6 — aynı numara farklı isim uyarısı
![](e_ders_uyari.png)
### 8 + 7 — "kayıtlı (ortak)" görünümü ve silme bölümü
![](e_ortak_silme.png)
### 10 — koltuk yetersiz uyarısı
![](e_sinav_uyari.png)
### 2 — saat geçersiz uyarısı
![](e_saat_uyarisi.png)

## Madde 3 — bellek (tahmini, ESP32 32 bit)
| Kalem | Önce | Sonra |
|---|---|---|
| Olay günlüğü (≈250 B/olay) | 300 olay ≈ 73 KB | 120 olay ≈ 29 KB |
| Sınav geçmişi, 60 öğrenci, 10 sınav | 84 KB (küme) | 3.5 KB (matris) |
| Sınav geçmişi, 200 öğrenci, 10 sınav | 281 KB (küme) | 39 KB (matris) |
| Geçmiş dosyasını okuma | tüm dosya tek string | satır satır (akış) |

![bellek](bellek_tahmini.png)

Gerçek değer Adım 10'da seri porttan `durum` (bos_bellek) ile ölçülecek.

## Madde 14 — sahte sensörde "yanlış kişi"
Yanlış eşleşme artık kayıtlı parmaklarda da olabiliyor; Adım 4 bu modelle yeniden çalıştırıldı (her okutmanın geri bildirimi yine doğru).

| Gürültü | Kötü gör. / FRR / FAR | Doğru kişi | Yanlış kişi (yeni) | Yanlış kabul |
|---|---|---|---|---|
| Gürültüsüz | %0 / %0 / %0 | %100.0 | %0.0 | %0.0 |
| Düşük | %5 / %1 / %0.5 | %97.7 | %0.7 | %2.0 |
| Orta | %15 / %3 / %1 | %95.0 | %1.0 | %2.0 |
| Yüksek | %30 / %8 / %3 | %83.0 | %4.7 | %4.0 |

