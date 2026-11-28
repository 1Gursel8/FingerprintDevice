# Adım 3 — Hafızadaki parmak izleriyle karşılaştırma

## Ne yapıldı
- `lib/cekirdek/tanima.{h,cpp}`: `tani()` — AS608'e **Search** komutu: tampon 1'deki parmak, sensörün belleğindeki **tüm şablonlarla** karşılaştırılır; dönen şablon numarası `/sablonlar.csv` ile öğrenciye çevrilir. Sonuçlar: TANINDI, TANINMADI, SAHIPSIZ_SABLON (sensörde var ama tabloda yok), SENSOR_HATASI. `derseKayitli()` ders listesi kontrolü.
- `Cihaz` bekleme modu: okutma → karşılaştırma → olay günlüğüne `TANIMA` olayı (şablon no, skor) → ekran mesajı.
- Sanal cihaz: `deney tanima` — kayıt + toplu okutma; gürültü parametreleri Adım 4'te kullanılacak.

## Birim testleri
**8/8 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_kayitli_parmak_taninir | GEÇTİ |  |
| test_kayitsiz_parmak | GEÇTİ |  |
| test_sahipsiz_sablon | GEÇTİ |  |
| test_sensor_hatasi | GEÇTİ |  |
| test_derse_kayitli | GEÇTİ |  |
| test_toplu_dogruluk | GEÇTİ |  |
| test_cihaz_bekleme_tanima | GEÇTİ |  |
| test_yanlis_kisi_modeli | GEÇTİ |  |

![birim](birim_testleri.png)

## Uçtan uca karşılaştırma (gürültüsüz)
BLM4021'in 30 öğrencisi Kayıt Modu ile kaydedildi; 40 öğrencinin her biri 5 kez, rastgele sırayla okutuldu.

| Ölçüt | Okutma | Sonuç | Oran | Durum |
|---|---|---|---|---|
| Kayıtlı öğrenci okutması | 150 | 150 doğru kişi | %100.0 | GEÇTİ |
| Kayıtlı → yanlış kişi | 150 | 0 | %0.0 | GEÇTİ |
| Kayıtsız öğrenci okutması | 50 | 50 'Eşleşme yok' | %100.0 | GEÇTİ |
| Kayıtsız → yanlış kabul | 50 | 0 | %0.0 | GEÇTİ |
| Ekran: tanınan → ad soyad + numara | 150 | 150 |  | GEÇTİ |
| Parmak → ekran gecikmesi (sanal) | 200 | ort 504 ms | en çok 550 ms | GEÇTİ |

![özet](dogruluk_ozeti.png)

![matris](karsilastirma_matrisi.png)

![gecikme](gecikme.png)

### Örnek okutmalar
| okutulan | sonuc | bulunan | sablon | skor | ekran1 | ekran3 | renk | gecikme_ms |
|---|---|---|---|---|---|---|---|---|
| 99011035 | TANINMADI |  | nan | nan | EŞLEŞME YOK | tanınmadı | KIRMIZI | 460 |
| 99011038 | TANINMADI |  | nan | nan | EŞLEŞME YOK | tanınmadı | KIRMIZI | 490 |
| 99011029 | TANINDI | 99011029 | 29.0 | 207.0 | Gizem Sarı | EŞLEŞME VAR | YESIL | 520 |
| 99011037 | TANINMADI |  | nan | nan | EŞLEŞME YOK | tanınmadı | KIRMIZI | 490 |
| 99011035 | TANINMADI |  | nan | nan | EŞLEŞME YOK | tanınmadı | KIRMIZI | 530 |
| 99011035 | TANINMADI |  | nan | nan | EŞLEŞME YOK | tanınmadı | KIRMIZI | 510 |
| 99011022 | TANINDI | 99011022 | 22.0 | 108.0 | Yiğit Akın | EŞLEŞME VAR | YESIL | 530 |
| 99011001 | TANINDI | 99011001 | 1.0 | 134.0 | Ahmet Yılmaz | EŞLEŞME VAR | YESIL | 520 |

