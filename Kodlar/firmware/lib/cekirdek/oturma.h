// oturma.h — sınav oturma algoritması (Adım 6a, KARARLAR R6). Saf C++: Arduino'ya bağımlı değil.
// Salon: satır × sütun TEK KİŞİLİK koltuk (site girer). Koltuk adı: satır harfi + sütun no ("A1" en önde solda).
// Komşuluk: sağ, sol, ön, arka (4-komşuluk; çapraz komşu sayılmaz).
// Kural: o dersin ÖNCEKİ TÜM SINAVLARINDA komşu olmuş iki öğrenci yeniden komşu yapılmaz.
// İki yöntem:
//  1) planOlustur (cihazın kullandığı): sınav başlarken derse kayıtlı herkes için plan — rastgele yerleşim, sonra
//     çakışan öğrencinin koltuğu başka koltukla değiştirilerek (yerel arama) çakışma 0'a indirilir. Öğrenci okutunca
//     plandaki koltuğu verilir; gelmeyenin koltuğu boş kalır. İlk sınavda geçmiş boş → plan tamamen rastgele.
//  2) koltukSec (anlık, yedek): okutma anında boş koltuklardan, dolu komşularıyla çakışmayanlar arasından RASTGELE
//     biri; hiç yoksa çakışması EN AZ olanlardan biri. Salon dolarken son gelenlere seçenek kalmayabilir.
#pragma once
#include <set>
#include <string>
#include <utility>
#include <vector>
#include "rastgele.h"

namespace cekirdek {

struct Salon {
    int satir = 6, sutun = 8;
    int koltukSayisi() const { return satir * sutun; }
};

using Cift = std::pair<std::string, std::string>;   // (küçük numara, büyük numara)
using Gecmis = std::set<Cift>;                      // önceki sınavlarda komşu olmuş çiftler
using Yerlesim = std::vector<std::string>;          // koltuk no → öğrenci numarası ("" = boş)

Cift ciftYap(const std::string& a, const std::string& b);
std::string koltukAdi(int k, const Salon& s);                  // 0 → "A1", sutun → "B1"
int koltukNo(const std::string& ad, const Salon& s);           // "C4" → no (geçersizse -1)
std::vector<int> komsular(int k, const Salon& s);              // sol, sağ, ön, arka (salon içinde olanlar)

// k koltuğuna 'numara' oturursa dolu komşularından kaçıyla geçmişte komşu olmuş?
int cakismaSayisi(const Yerlesim& y, const Salon& s, int k, const std::string& numara, const Gecmis& g);

// Okutma anında koltuk seçer. Salon doluysa -1. cakisma_cikti verilirse seçilen koltuğun çakışma sayısı yazılır.
int koltukSec(const Yerlesim& y, const Salon& s, const std::string& numara, const Gecmis& g, Rastgele& rng,
              int* cakisma_cikti = nullptr);

// Sınav başında oturma planı (yöntem 1). ogrenciler.size() > koltuk ise fazlası plana girmez.
// adim_cikti: kaç yerel arama adımı kullanıldı. Dönen plan en az çakışmalı bulunan yerleşimdir.
Yerlesim planOlustur(const std::vector<std::string>& ogrenciler, const Salon& s, const Gecmis& g, Rastgele& rng,
                     int max_adim = 20000, int* adim_cikti = nullptr);
// Aynısı, geçmiş doğrudan öğrenci indeksli N×N bayt matrisiyle (gecmis[a*N+b] = 1: a ile b önceden komşu).
// Cihaz bunu kullanır: büyük derslerde string çifti kümesinden çok daha az bellek (60 öğrenci → 3,6 KB).
// cakisma_cikti: dönen planın çakışma sayısı.
Yerlesim planOlusturMatris(const std::vector<std::string>& ogrenciler, const Salon& s,
                           const std::vector<uint8_t>& gecmis, Rastgele& rng, int max_adim = 20000,
                           int* adim_cikti = nullptr, int* cakisma_cikti = nullptr);

// Yerleşimdeki tüm komşu çiftleri (sınav kapanınca geçmişe eklenir)
std::vector<Cift> komsuCiftleri(const Yerlesim& y, const Salon& s);
// Yerleşimde geçmişte de komşu olan çift sayısı (0 = kural tam sağlandı)
int toplamCakisma(const Yerlesim& y, const Salon& s, const Gecmis& g);

}  // namespace cekirdek
