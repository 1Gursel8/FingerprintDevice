# Adım 6a — Sınav oturma algoritması

## Kural (KARARLAR R6)
Salon siteden **satır × sütun** tek kişilik koltuk olarak girilir; koltuk adı satır harfi + sütun numarası (A1 en önde solda). Bir öğrencinin komşuları **sağ, sol, ön ve arka** koltuklardır. O dersin **önceki tüm sınavlarında** komşu olmuş iki öğrenci yeni sınavda yine komşu olursa buna **çakışma** denir. İlk sınavda geçmiş boştur, düzen tamamen rastgeledir.

## Algoritma
**Plan yöntemi (cihazın kullandığı)** — `lib/cekirdek/oturma.cpp: planOlustur()`:
1. Sınav başlatılınca derse kayıtlı öğrenciler **rastgele** koltuklara dağıtılır.
2. Çakışan bir öğrenci rastgele seçilir; diğer her koltukla (dolu ya da boş) yer değiştirmenin çakışma sayısına etkisi hesaplanır ve en iyisi uygulanır (eşitlikte rastgele). İyileşme yoksa küçük olasılıkla rastgele bir takas yapılır (yerel tuzaktan kaçış). Çakışma 0 olunca ya da 3000 adımda durulur; bulunan **en az çakışmalı** düzen kullanılır.
3. Öğrenci parmağını okutunca plandaki koltuğu ekranda gösterilir; gelmeyenin koltuğu boş kalır (boş koltuk yeni komşuluk oluşturmaz).
4. Sınav kapanınca oluşan tüm komşu çiftleri o dersin geçmişine eklenir.

**Anlık yöntem (yedek, karşılaştırma için)** — `koltukSec()`: okutma anında, dolu komşularıyla çakışmayan boş koltuklardan rastgele biri; yoksa en az çakışanı. Salon dolarken son gelenlerin seçeneği kalmadığı için tam dolu salonlarda zayıftır. Bu yüzden cihazda plan yöntemi kullanılır.

**Karşılaştırma**: aynı geliş sırasıyla kuralsız rastgele yerleşim.

## Birim testleri
**14/14 test geçti**

| Test | Durum | Ayrıntı |
|---|---|---|
| test_koltuk_adlari | GEÇTİ |  |
| test_komsular | GEÇTİ |  |
| test_cift_ve_cakisma | GEÇTİ |  |
| test_salon_dolu | GEÇTİ |  |
| test_tek_uygun_koltuk | GEÇTİ |  |
| test_en_az_cakisma | GEÇTİ |  |
| test_tekrarlanabilir_ve_rastgele | GEÇTİ |  |
| test_komsu_ciftleri | GEÇTİ |  |
| test_coklu_sinav_istatistik | GEÇTİ |  |
| test_plan_gecerli | GEÇTİ |  |
| test_plan_ilk_sinav_rastgele | GEÇTİ |  |
| test_plan_tam_dolu_salon | GEÇTİ |  |
| test_plan_cozumsuz | GEÇTİ |  |
| test_plan_matris_esdeger | GEÇTİ |  |

![birim](birim_testleri.png)

## Senaryolar (100 tohum × 8 ardışık sınav)
Her sınavda öğrencilerin geliş sırası rastgeledir; her yöntem kendi geçmişini biriktirir.

| Senaryo | Sınav | Rastgele: ort. çakışma | Anlık: ort. çakışma | Plan: ort. çakışma | Plan: çakışmasız tohum | Plan süresi ms (Mac) ort/en çok |
|---|---|---|---|---|---|---|
| 6×8 salon, 30 öğrenci (%62 dolu) | 2 | 2.00 | 0.00 | 0.00 | %100 | 0.4 / 1 |
|  | 4 | 6.56 | 0.00 | 0.00 | %100 | 0.6 / 1 |
|  | 6 | 9.99 | 0.00 | 0.00 | %100 | 0.7 / 1 |
|  | 8 | 12.66 | 0.03 | 0.00 | %100 | 0.8 / 1 |
| 6×8 salon, 40 öğrenci (%83 dolu) | 2 | 4.10 | 0.00 | 0.00 | %100 | 0.8 / 1 |
|  | 4 | 11.13 | 0.00 | 0.00 | %100 | 1.1 / 2 |
|  | 6 | 17.74 | 0.29 | 0.00 | %100 | 1.3 / 2 |
|  | 8 | 22.88 | 1.90 | 0.00 | %100 | 1.5 / 2 |
| 6×8 salon, 48 öğrenci (tam dolu) | 2 | 5.71 | 0.22 | 0.00 | %100 | 1.2 / 1 |
|  | 4 | 16.65 | 1.56 | 0.00 | %100 | 1.7 / 2 |
|  | 6 | 25.75 | 4.60 | 0.00 | %100 | 2.0 / 2 |
|  | 8 | 33.46 | 9.44 | 0.00 | %100 | 2.5 / 3 |
| 5×6 salon, 30 öğrenci (tam dolu, küçük) | 2 | 4.91 | 0.45 | 0.00 | %100 | 0.5 / 1 |
|  | 4 | 14.87 | 3.35 | 0.00 | %100 | 0.7 / 1 |
|  | 6 | 21.85 | 10.04 | 0.00 | %100 | 1.7 / 4 |
|  | 8 | 27.37 | 18.88 | 9.02 | %0 | 41.0 / 56 |

![özet](senaryo_ozeti.png)

![karşılaştırma](yontem_karsilastirma.png)

![başarı](plan_basari_orani.png)

**Yorum:** Kuralsız rastgele yerleşimde çakışma sınav sayısıyla doğrusal artar. Anlık yöntem boş koltuk bol olduğunda (A) yeterlidir ama salon doldukça zayıflar. Plan yöntemi A, B ve C'de 8 sınav boyunca **her tohumda 0 çakışma** verir. Küçük ve tam dolu salonda (D, 30 kişi / 30 koltuk) birkaç sınav sonra öğrenci çiftlerinin çoğu önceden komşu olduğundan çakışmasız düzen matematiksel olarak zorlaşır; o noktada plan **en az çakışmalı** düzeni seçer ve yine diğer yöntemlerden çok daha iyidir.

## Bağımsız denetim
İlk tohumun tüm yerleşimleri Python'da sıfırdan denetlendi: her sınavda her öğrencinin şimdiki komşuları ile önceki tüm sınavlardaki komşularının kesişimi.

| Senaryo | Yöntem | Sınav 1..8 çakışan çift (Python) | C++ ile aynı mı |
|---|---|---|---|
| 6×8 salon, 30 öğrenci (%62 dolu) | Kuralsız rastgele | 0 3 2 7 8 8 12 10 | GEÇTİ |
| 6×8 salon, 30 öğrenci (%62 dolu) | Anlık (okutma anında) | 0 0 0 0 0 0 0 0 | GEÇTİ |
| 6×8 salon, 30 öğrenci (%62 dolu) | Plan (sınav başında) — cihaz | 0 0 0 0 0 0 0 0 | GEÇTİ |
| 6×8 salon, 40 öğrenci (%83 dolu) | Kuralsız rastgele | 0 5 10 14 16 22 21 28 | GEÇTİ |
| 6×8 salon, 40 öğrenci (%83 dolu) | Anlık (okutma anında) | 0 0 0 0 0 1 0 2 | GEÇTİ |
| 6×8 salon, 40 öğrenci (%83 dolu) | Plan (sınav başında) — cihaz | 0 0 0 0 0 0 0 0 | GEÇTİ |
| 6×8 salon, 48 öğrenci (tam dolu) | Kuralsız rastgele | 0 3 13 12 24 29 25 29 | GEÇTİ |
| 6×8 salon, 48 öğrenci (tam dolu) | Anlık (okutma anında) | 0 0 2 2 3 4 7 12 | GEÇTİ |
| 6×8 salon, 48 öğrenci (tam dolu) | Plan (sınav başında) — cihaz | 0 0 0 0 0 0 0 0 | GEÇTİ |
| 5×6 salon, 30 öğrenci (tam dolu, küçük) | Kuralsız rastgele | 0 4 14 17 15 24 25 25 | GEÇTİ |
| 5×6 salon, 30 öğrenci (tam dolu, küçük) | Anlık (okutma anında) | 0 0 1 2 4 9 16 21 | GEÇTİ |
| 5×6 salon, 30 öğrenci (tam dolu, küçük) | Plan (sınav başında) — cihaz | 0 0 0 0 0 0 2 10 | GEÇTİ |

![denetim](bagimsiz_denetim.png)

### Öğrenci bazında örnek (senaryo C, plan, her sınavdan 3 öğrenci)
| Sınav | Öğrenci | Koltuk | Şimdiki komşular | Önceki sınavlardaki komşular | Ortak (çakışma) |
|---|---|---|---|---|---|
| 2 | 01 | B6 | 09 35 42 43 | 10 15 34 | ✓ yok |
| 2 | 02 | A8 | 10 15 | 23 35 | ✓ yok |
| 2 | 03 | B4 | 06 37 40 43 | 14 16 25 | ✓ yok |
| 3 | 01 | F4 | 05 12 31 | 09 10 15 34 35 42 43 | ✓ yok |
| 3 | 02 | E1 | 17 21 45 | 10 15 23 35 | ✓ yok |
| 3 | 03 | E5 | 05 08 29 31 | 06 14 16 25 37 40 43 | ✓ yok |
| 4 | 01 | A5 | 21 37 46 | 05 09 10 12 15 31 34 35 42 43 | ✓ yok |
| 4 | 02 | B3 | 29 44 47 48 | 10 15 17 21 23 35 45 | ✓ yok |
| 4 | 03 | B1 | 27 28 48 | 05 06 08 14 16 25 29 31 37 40 43 | ✓ yok |
| 5 | 01 | D5 | 02 06 27 36 | 05 09 10 12 15 21 31 34 35 37 42 43 46 | ✓ yok |
| 5 | 02 | E5 | 01 04 08 43 | 10 15 17 21 23 29 35 44 45 47 48 | ✓ yok |
| 5 | 03 | A2 | 11 18 44 | 05 06 08 14 16 25 27 28 29 31 37 40 43 48 | ✓ yok |
| 6 | 01 | A7 | 17 26 38 | 02 05 06 09 10 12 15 21 27 31 34 35 36 37 42 43 46 | ✓ yok |
| 6 | 02 | B8 | 26 38 41 | 01 04 08 10 15 17 21 23 29 35 43 44 45 47 48 | ✓ yok |
| 6 | 03 | B1 | 04 07 34 | 05 06 08 11 14 16 18 25 27 28 29 31 37 40 43 44 48 | ✓ yok |
| 7 | 01 | D3 | 16 18 23 45 | 02 05 06 09 10 12 15 17 21 26 27 31 34 35 36 37 38 42 43 46 | ✓ yok |
| 7 | 02 | F2 | 12 27 30 | 01 04 08 10 15 17 21 23 26 29 35 38 41 43 44 45 47 48 | ✓ yok |
| 7 | 03 | A7 | 13 33 46 | 04 05 06 07 08 11 14 16 18 25 27 28 29 31 34 37 40 43 44 48 | ✓ yok |
| 8 | 01 | B1 | 30 33 44 | 02 05 06 09 10 12 15 16 17 18 21 23 26 27 31 34 35 36 37 38 42 43 45 46 | ✓ yok |
| 8 | 02 | D6 | 20 25 32 34 | 01 04 08 10 12 15 17 21 23 26 27 29 30 35 38 41 43 44 45 47 48 | ✓ yok |
| 8 | 03 | F1 | 39 42 | 04 05 06 07 08 11 13 14 16 18 25 27 28 29 31 33 34 37 40 43 44 46 48 | ✓ yok |


## Her sınav düzeni (tohum 1)
### Senaryo C — tam dolu 6×8 salon
![C plan](duzenler_C_plan.png)

![C anlık](duzenler_C_algoritma.png)

![C rastgele](duzenler_C_rastgele.png)

### Senaryo D — tam dolu 5×6 salon
![D plan](duzenler_D_plan.png)

![D anlık](duzenler_D_algoritma.png)

![D rastgele](duzenler_D_rastgele.png)
