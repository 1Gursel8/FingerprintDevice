// oturma.cpp — koltuk adlandırma, komşuluk ve kurallı rastgele koltuk seçimi.
#include "oturma.h"
#include <algorithm>
#include <cstdlib>

namespace cekirdek {

Cift ciftYap(const std::string& a, const std::string& b) { return a < b ? Cift(a, b) : Cift(b, a); }

std::string koltukAdi(int k, const Salon& s) {
    if (k < 0 || k >= s.koltukSayisi()) return "?";
    return std::string(1, (char)('A' + k / s.sutun)) + std::to_string(k % s.sutun + 1);
}

int koltukNo(const std::string& ad, const Salon& s) {
    if (ad.size() < 2) return -1;
    int satir = ad[0] - 'A';
    int sutun = std::atoi(ad.c_str() + 1) - 1;
    if (satir < 0 || satir >= s.satir || sutun < 0 || sutun >= s.sutun) return -1;
    return satir * s.sutun + sutun;
}

std::vector<int> komsular(int k, const Salon& s) {
    std::vector<int> n;
    int r = k / s.sutun, c = k % s.sutun;
    if (c > 0) n.push_back(k - 1);               // sol
    if (c < s.sutun - 1) n.push_back(k + 1);     // sağ
    if (r > 0) n.push_back(k - s.sutun);         // ön
    if (r < s.satir - 1) n.push_back(k + s.sutun);  // arka
    return n;
}

int cakismaSayisi(const Yerlesim& y, const Salon& s, int k, const std::string& numara, const Gecmis& g) {
    int n = 0;
    for (int j : komsular(k, s))
        if (!y[j].empty() && g.count(ciftYap(numara, y[j]))) n++;
    return n;
}

int koltukSec(const Yerlesim& y, const Salon& s, const std::string& numara, const Gecmis& g, Rastgele& rng,
              int* cakisma_cikti) {
    int en_az = 1 << 30;
    std::vector<int> adaylar;   // en az çakışmalı boş koltuklar
    for (int k = 0; k < s.koltukSayisi(); k++) {
        if (!y[k].empty()) continue;
        int c = cakismaSayisi(y, s, k, numara, g);
        if (c < en_az) { en_az = c; adaylar.clear(); }
        if (c == en_az) adaylar.push_back(k);
    }
    if (adaylar.empty()) return -1;   // salon dolu
    if (cakisma_cikti) *cakisma_cikti = en_az;
    return adaylar[rng.aralik((uint32_t)adaylar.size())];
}

// ---------- plan (yerel arama) ----------
// İç gösterim: koltuk → öğrenci indeksi (-1 boş), geçmiş → n×n bayt matrisi (hızlı arama; ESP32'de de yeterince hızlı)
namespace {
struct PlanDurumu {
    const Salon& s;
    int n;                                // matrisin kenarı (öğrenci sayısı)
    const std::vector<uint8_t>& gecmis;   // gecmis[a*n+b] = 1 → a ile b önceden komşu
    std::vector<int> koltuk_ogr;          // koltuk → öğrenci (-1)
    std::vector<int> ogr_koltuk;          // öğrenci → koltuk
    std::vector<std::vector<int>> komsu;  // koltuk → komşu koltuklar
    bool g(int a, int b) const { return a >= 0 && b >= 0 && gecmis[a * n + b]; }
    // k koltuğundaki öğrencinin çakışma sayısı
    int yerel(int k) const {
        int a = koltuk_ogr[k], c = 0;
        if (a < 0) return 0;
        for (int j : komsu[k]) c += g(a, koltuk_ogr[j]);
        return c;
    }
    int toplam() const {
        int t = 0;
        for (int k = 0; k < s.koltukSayisi(); k++) t += yerel(k);
        return t / 2;
    }
    // ka ile kb koltuklarının içeriğini değiştirmenin toplam çakışmaya etkisi
    // Kesin hesap: yalnız ka veya kb'ye dokunan çiftler değişir; ka–kb komşuysa aralarındaki çift bir kez sayılır
    int fark(int ka, int kb) {
        bool bitisik = false;
        for (int j : komsu[ka]) bitisik |= j == kb;
        auto dokunan = [&]() {
            int t = yerel(ka) + yerel(kb);
            if (bitisik && g(koltuk_ogr[ka], koltuk_ogr[kb])) t--;
            return t;
        };
        int once = dokunan();
        takas(ka, kb);
        int sonra = dokunan();
        takas(ka, kb);
        return sonra - once;
    }
    void takas(int ka, int kb) {
        std::swap(koltuk_ogr[ka], koltuk_ogr[kb]);
        if (koltuk_ogr[ka] >= 0) ogr_koltuk[koltuk_ogr[ka]] = ka;
        if (koltuk_ogr[kb] >= 0) ogr_koltuk[koltuk_ogr[kb]] = kb;
    }
};
}  // namespace

Yerlesim planOlustur(const std::vector<std::string>& ogrenciler, const Salon& s, const Gecmis& g, Rastgele& rng,
                     int max_adim, int* adim_cikti) {
    const int N = (int)ogrenciler.size();
    std::vector<uint8_t> m((size_t)N * N, 0);
    for (int a = 0; a < N; a++)
        for (int b = a + 1; b < N; b++)
            if (g.count(ciftYap(ogrenciler[a], ogrenciler[b]))) m[a * N + b] = m[b * N + a] = 1;
    return planOlusturMatris(ogrenciler, s, m, rng, max_adim, adim_cikti);
}

Yerlesim planOlusturMatris(const std::vector<std::string>& ogrenciler, const Salon& s,
                           const std::vector<uint8_t>& gecmis, Rastgele& rng, int max_adim, int* adim_cikti,
                           int* cakisma_cikti) {
    const int K = s.koltukSayisi();
    const int N = (int)ogrenciler.size();
    const int n = std::min(N, K);   // plana girebilecek öğrenci sayısı
    PlanDurumu d{s, N, gecmis, std::vector<int>(K, -1), std::vector<int>(N, -1), {}};
    for (int k = 0; k < K; k++) d.komsu.push_back(komsular(k, s));
    // 1) rastgele başlangıç: koltukları karıştır, öğrencileri sırayla yerleştir
    std::vector<int> koltuklar(K);
    for (int k = 0; k < K; k++) koltuklar[k] = k;
    for (int i = K - 1; i > 0; i--) std::swap(koltuklar[i], koltuklar[rng.aralik(i + 1)]);
    for (int a = 0; a < n; a++) { d.koltuk_ogr[koltuklar[a]] = a; d.ogr_koltuk[a] = koltuklar[a]; }
    // 2) yerel arama: çakışan bir öğrenci seç, onu en iyi koltukla takasla
    int simdiki = d.toplam(), en_iyi = simdiki, adim = 0;
    std::vector<int> en_iyi_yer = d.koltuk_ogr;
    std::vector<int> cakisan;
    while (simdiki > 0 && adim < max_adim) {
        adim++;
        cakisan.clear();
        for (int k = 0; k < K; k++) if (d.yerel(k) > 0) cakisan.push_back(k);
        int ka = cakisan[rng.aralik((uint32_t)cakisan.size())];
        int en_fark = 1 << 30;
        std::vector<int> secenek;
        for (int kb = 0; kb < K; kb++) {
            if (kb == ka) continue;
            int f = d.fark(ka, kb);
            if (f < en_fark) { en_fark = f; secenek.clear(); }
            if (f == en_fark) secenek.push_back(kb);
        }
        int kb = secenek[rng.aralik((uint32_t)secenek.size())];
        if (en_fark > 0 && rng.ondalik() < 0.7) kb = (ka + 1 + rng.aralik(K - 1)) % K;   // yerel tuzaktan kaçış
        d.takas(ka, kb);
        simdiki = d.toplam();
        if (simdiki < en_iyi) { en_iyi = simdiki; en_iyi_yer = d.koltuk_ogr; }
    }
    if (adim_cikti) *adim_cikti = adim;
    if (cakisma_cikti) *cakisma_cikti = en_iyi;
    Yerlesim y(K);
    for (int k = 0; k < K; k++) if (en_iyi_yer[k] >= 0) y[k] = ogrenciler[en_iyi_yer[k]];
    return y;
}

std::vector<Cift> komsuCiftleri(const Yerlesim& y, const Salon& s) {
    std::vector<Cift> c;
    for (int k = 0; k < s.koltukSayisi(); k++) {
        if (y[k].empty()) continue;
        int r = k / s.sutun, col = k % s.sutun;
        if (col < s.sutun - 1 && !y[k + 1].empty()) c.push_back(ciftYap(y[k], y[k + 1]));        // sağ komşu
        if (r < s.satir - 1 && !y[k + s.sutun].empty()) c.push_back(ciftYap(y[k], y[k + s.sutun]));  // arka komşu
    }
    return c;
}

int toplamCakisma(const Yerlesim& y, const Salon& s, const Gecmis& g) {
    int n = 0;
    for (auto& c : komsuCiftleri(y, s)) n += g.count(c) ? 1 : 0;
    return n;
}

}  // namespace cekirdek
