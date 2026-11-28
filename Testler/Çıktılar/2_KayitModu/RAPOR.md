# Adım 2 — Kayıt Modu

## Ne yapıldı
- `lib/cekirdek/veri.{h,cpp}`: dosya biçimleri. `/dersler.csv` (kod;ad), **ders koduyla klasör** `/<DERS>/ogrenciler.csv` (sablon_id;numara;ad;soyad; 0 = henüz kayıtsız), `/sablonlar.csv` (sensördeki her şablonun sahibi). Ders kodu verilmezse ders adından üretilir ("Gömülü Sistemler" → `GOMULUSISTEMLER`).
- `lib/cekirdek/kayit_modu.{h,cpp}`: dersin listesini **sırayla** dolaşır. Her öğrenci: okutma 1 (parmak başka öğrenciye kayıtlı mı diye sensörde aranır) → kaldır → okutma 2 → RegModel → ilk boş şablon numarasına Store → **önce dosyalar yazılır, sonra** "KAYDEDİLDİ". Uyuşmazlıkta aynı öğrenci baştan. Başka derste şablonu olan öğrenci okutma yapmadan aynı şablonu alır. Atla / bitir komutları; yeniden başlatınca ilk kayıtsız öğrenciden devam eder.
- `lib/cekirdek/cihaz.{h,cpp}`: modları yöneten sınıf (BEKLEME, KAYIT; sonraki adımlarda DERS, SINAV), ekran zamanlaması, olay günlüğü, JSON komutları: `ders_ekle`, `kayit_baslat`, `kayit_atla`, `kayit_bitir`.
- Sanal cihaz: `DiskDepo` (cihaz dosyalarını Mac'te bir klasöre yazar), sentetik veri (`Testler/veri/sentetik_ogrenciler.csv`: 40 öğrenci, BLM4021: 1–30, BLM3011: 21–40).

## Birim testleri
**13/13 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_ders_dosyalari | GEÇTİ |  |
| test_ders_kodu_addan | GEÇTİ |  |
| test_sirali_kayit | GEÇTİ |  |
| test_uyusmayan_okutma | GEÇTİ |  |
| test_ayni_parmak_iki_ogrenci | GEÇTİ |  |
| test_atla_ve_devam | GEÇTİ |  |
| test_ikinci_ders_ortak_sablon | GEÇTİ |  |
| test_mod_kurallari | GEÇTİ |  |
| test_olaylar | GEÇTİ |  |
| test_kapasite_dolu | GEÇTİ |  |
| test_sahipsiz_sablon_uzerine_yazilir | GEÇTİ |  |
| test_isim_uyarisi | GEÇTİ |  |
| test_silme_ve_temizleme | GEÇTİ |  |

![birim](birim_testleri.png)

## Simülasyon: iki dersin sıralı kaydı
%15 kötü görüntü, %10 ikinci okutmada başka parmak, %5 gelmeyen öğrenci (atlanır). Önce BLM4021 (30 öğrenci), sonra BLM3011 (20 öğrenci; 10'u ortak).

| Ders | Öğrenci | Yeni kayıt | Ortak (okutmasız) | Atlanan | Okutma | Hatalı okutma | Ort. süre/öğrenci (sn) |
|---|---|---|---|---|---|---|---|
| BLM4021 Gömülü Sistemler | 30 | 29 | 0 | 1 | 64 | 3 | 2.7 |
| BLM3011 Mikroişlemciler | 20 | 10 | 10 | 0 | 20 | 0 | 2.7 |

![özet](ders_ozeti.png)

![harita](kayit_haritasi.png)

![okutma](okutma_sayisi.png)

## Oluşan dosyaların kontrolü
| Kontrol | Durum | Ayrıntı |
|---|---|---|
| C1 dersler.csv: 2 ders, doğru adlar | GEÇTİ | BLM4021, BLM3011 |
| C2 /<DERS>/ogrenciler.csv: öğrenciler aynı sırada | GEÇTİ | BLM4021: 30 / BLM3011: 20 |
| C3 Kaydedilenin şablonu > 0, atlananın 0 | GEÇTİ | 39 kayıt, 1 atlanan |
| C4 sablonlar.csv: şablon no ve numara tekil | GEÇTİ | 39 şablon |
| C5 Ortak öğrenci iki derste aynı şablon (okutmasız) | GEÇTİ | 10/10 ortak öğrenci |
| C6 Sensördeki şablon = doğru öğrencinin parmağı | GEÇTİ | sensör tablosu ↔ sablonlar.csv |
| C7 Sensör şablon sayısı = sablonlar.csv satır sayısı | GEÇTİ | 39 = 39 |
| C8 Yanlış parmak (uyuşmayan okutma) hiç kaydedilmedi | GEÇTİ | 3 hatalı okutma reddedildi |

![kontroller](dosya_kontrolleri.png)

**20 farklı tohumla tekrar:** tüm çalıştırmalarda 8/8 kontrol geçti (kayıt: 35–40, atlanan: 0–8, reddedilen hatalı okutma: 0–9).

### Cihazdaki dosya ağacı (`simulasyon/cihaz/`)
```
BLM3011/ogrenciler.csv
BLM4021/ogrenciler.csv
dersler.csv
sablonlar.csv
```
### `BLM3011/ogrenciler.csv` (ilk satırlar)
```
sablon_id;numara;ad;soyad
20;99011021;Tuğba;Erdoğan
21;99011022;Yiğit;Akın
22;99011023;Irmak;Ünal
23;99011024;Hakan;Işık
24;99011025;Nur;Bulut
25;99011026;Deniz;Tekin
26;99011027;Ece;Korkmaz
27;99011028;Furkan;Avcı
28;99011029;Gizem;Sarı
29;99011030;Hüseyin;Taş
30;99011031;Melis;Bozkurt
31;99011032;Onur;Erdem
32;99011033;Pınar;Keskin
```
### Ekran günlüğü (ilk öğrenciler)
```
BLM4021 t=10ms | KAYIT BLM4021 1/30 | Ahmet Yılmaz | 99011001 | Parmağı kaldırın
BLM4021 t=1010ms | KAYIT BLM4021 1/30 | Ahmet Yılmaz | 99011001 | Aynı parmak (2/2)
BLM4021 t=1510ms | KAYDEDİLDİ | Ahmet Yılmaz | 99011001 | Şablon no: 1
BLM4021 t=2810ms | KAYIT BLM4021 2/30 | Ayşe Demir | 99011002 | Parmağı kaldırın
BLM4021 t=3410ms | KAYIT BLM4021 2/30 | Ayşe Demir | 99011002 | Aynı parmak (2/2)
BLM4021 t=3810ms | KAYDEDİLDİ | Ayşe Demir | 99011002 | Şablon no: 2
BLM4021 t=4910ms | KAYIT BLM4021 3/30 | Mehmet Kaya | 99011003 | Parmağı kaldırın
BLM4021 t=5810ms | KAYIT BLM4021 3/30 | Mehmet Kaya | 99011003 | Aynı parmak (2/2)
BLM4021 t=6410ms | KAYDEDİLDİ | Mehmet Kaya | 99011003 | Şablon no: 3
```
