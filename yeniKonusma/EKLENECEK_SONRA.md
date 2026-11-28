> ⚠ GEÇERSİZ — ESKİ PLAN. Güncel kararlar `Planlama/KARARLAR.md`; bkz. `_GECERSIZ_OKU_BENI.md`.

# EKLENECEK SONRA

> ⚠ **Bu listedeki özellikler şu an yapılmayacak.** Çekirdek sistem (`PROJE.md` §5.1) bitip test edildikten sonra, ekip isterse eklenebilir (hedef 7).
> Yapay zekâ bu dosyadaki bir maddeyi **kullanıcı açıkça istemeden yazmaz**. Bir madde eklenmeye karar verilince önce `SISTEM_MIMARISI.md`, `PROJE.md` ve `TESTLER.md` güncellenir, sonra kod yazılır.

## Sınav ve salon
| Özellik | Kısaca | Ne gerekir |
|---|---|---|
| Salon düzeni ekleme | Panelden farklı sınıflar tanımlama (sıra/sütun sayısı, kırık masa, tekli masa) | Salon dosyası, panelde ızgara düzenleyici, oturma kütüphanesinde değişken salon |
| Çapraz komşuluk | Çapraz koltukları da komşu sayma | Oturma kütüphanesinde bir ayar |
| Sınavda ilk dakikalarda çıkış yasağı | İlk 20 dk teslim okutması reddedilir | Sınav kuralına bir satır |
| Ayarlanabilir giriş süresi | 10/15 dk sınırlarının panelden değiştirilmesi | Ayar dosyası + panel alanları |

## Ders ve oturum
| Özellik | Kısaca | Ne gerekir |
|---|---|---|
| Otomatik oturum | Ders programına (gün/saat) göre cihazın dersi kendisi açması | Programlı ders listesi, zaman kontrolü |
| Ardışık dersler | Biri biterken diğerinin otomatik başlaması | Otomatik oturuma bağlı |
| Devam istatistikleri | Öğrenci başına dönem devamsızlık oranı, sınırı aşanların uyarısı | Kayıtlardan hesaplama, panel/Excel sayfası |
| Toplu öğrenci kaydı | Liste yükleyip herkesi sırayla kaydettirme | Panelde yükleme, sıralı kayıt akışı |

## Parmak izi
| Özellik | Kısaca | Ne gerekir |
|---|---|---|
| Şüpheli okutma | Düşük eşleşme skorlu okutmaları işaretleme | Skor eşiği ayarı |
| Güvenlik seviyesi ve FAR/FRR ölçümü | Sensör hassasiyetinin ölçülerek seçilmesi (rapora tablo) | 10+ gönüllü, ölçüm prosedürü |
| Şablon yedekleme | Sensördeki şablonların cihaza/bilgisayara yedeklenmesi | Sensörden şablon okuma komutları |

## Ağ ve depolama
| Özellik | Kısaca | Ne gerekir |
|---|---|---|
| Okul/telefon ağına bağlanma | Cihazın kendi ağı yerine mevcut Wi-Fi'a bağlanması; laptop internette kalır | Wi-Fi ayarları, IP bulma |
| İnternetten saat (NTP) | Saatin otomatik düzeltilmesi | İnternetli ağ |
| Panel şifresi | Siteye girişte kullanıcı adı/şifre | Web sunucusunda kimlik doğrulama |
| Anlık panel güncellemesi | Sorgulama yerine WebSocket ile anında güncelleme | WebSocket |
| SD kart yedeği | Kayıtların ayrıca SD karta yazılması | microSD modülü (SPI; pinler `DEVRE_YAPISI.md` §3'te boş bırakıldı) |
| Eski kayıtların temizlenmesi | Flash bellek dolarken eski, aktarılmış kayıtların silinmesi | Saklama kuralı |
| Kablosuz güncelleme (OTA) | Firmware'i USB'siz yükleme | OTA bölümlemesi |
