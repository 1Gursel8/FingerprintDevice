// test_06_oturma — Adım 6a: oturma algoritması (koltuk adları, komşuluk, kurallı rastgele seçim, çok sınavlı istatistik).
#include <unity.h>
#include <algorithm>
#include <set>
#include <string>
#include "oturma.h"

using namespace cekirdek;

void setUp() {}
void tearDown() {}

static std::string no(int i) { return std::to_string(99011000 + i); }

void test_koltuk_adlari() {
    Salon s{6, 8};
    TEST_ASSERT_EQUAL_STRING("A1", koltukAdi(0, s).c_str());
    TEST_ASSERT_EQUAL_STRING("A8", koltukAdi(7, s).c_str());
    TEST_ASSERT_EQUAL_STRING("B1", koltukAdi(8, s).c_str());
    TEST_ASSERT_EQUAL_STRING("F8", koltukAdi(47, s).c_str());
    for (int k = 0; k < 48; k++) TEST_ASSERT_EQUAL_INT(k, koltukNo(koltukAdi(k, s), s));
    TEST_ASSERT_EQUAL_INT(-1, koltukNo("G1", s));
    TEST_ASSERT_EQUAL_INT(-1, koltukNo("A9", s));
    Salon b{3, 12};
    TEST_ASSERT_EQUAL_STRING("C12", koltukAdi(35, b).c_str());
    TEST_ASSERT_EQUAL_INT(35, koltukNo("C12", b));
}

void test_komsular() {
    Salon s{6, 8};
    auto sirali = [&](int k) { auto v = komsular(k, s); std::sort(v.begin(), v.end()); return v; };
    TEST_ASSERT_EQUAL_INT(2, (int)komsular(0, s).size());      // köşe
    TEST_ASSERT_EQUAL_INT(3, (int)komsular(3, s).size());      // ön kenar
    TEST_ASSERT_EQUAL_INT(4, (int)komsular(19, s).size());     // orta
    auto v = sirali(19);                                       // C4: sol 18, sağ 20, ön 11, arka 27
    int beklenen[] = {11, 18, 20, 27};
    for (int i = 0; i < 4; i++) TEST_ASSERT_EQUAL_INT(beklenen[i], v[i]);
    TEST_ASSERT_EQUAL_INT(2, (int)komsular(47, s).size());
    // tek satırlı salon: ön/arka yok
    Salon t{1, 5};
    TEST_ASSERT_EQUAL_INT(2, (int)komsular(2, t).size());
}

void test_cift_ve_cakisma() {
    TEST_ASSERT_TRUE(ciftYap("b", "a") == ciftYap("a", "b"));
    Salon s{2, 3};
    Yerlesim y(6);
    y[0] = no(1);
    y[4] = no(2);
    Gecmis g{ciftYap(no(1), no(3)), ciftYap(no(2), no(3))};
    // koltuk 1 (A2): komşuları 0 (no1), 2, 4 (no2) → no3 için 2 çakışma
    TEST_ASSERT_EQUAL_INT(2, cakismaSayisi(y, s, 1, no(3), g));
    TEST_ASSERT_EQUAL_INT(0, cakismaSayisi(y, s, 1, no(4), g));
}

// Salon doluyken -1
void test_salon_dolu() {
    Salon s{2, 2};
    Yerlesim y{no(1), no(2), no(3), no(4)};
    Rastgele r(1);
    TEST_ASSERT_EQUAL_INT(-1, koltukSec(y, s, no(5), {}, r));
}

// Tek çakışmasız koltuk varken 100 tohumun hepsinde o seçilir
void test_tek_uygun_koltuk() {
    Salon s{1, 5};
    Yerlesim y{no(1), "", no(2), "", ""};   // boş: 1, 3, 4
    Gecmis g{ciftYap(no(9), no(1)), ciftYap(no(9), no(2))};
    for (uint32_t t = 1; t <= 100; t++) {
        Rastgele r(t);
        int c = -1;
        TEST_ASSERT_EQUAL_INT(4, koltukSec(y, s, no(9), g, r, &c));   // 1: no1/no2 komşu, 3: no2 komşu
        TEST_ASSERT_EQUAL_INT(0, c);
    }
}

// Hiç çakışmasız koltuk yoksa en az çakışanlardan biri
void test_en_az_cakisma() {
    Salon s{1, 4};
    Yerlesim y{no(1), "", no(2), ""};       // boş: 1 (no1,no2 komşu), 3 (no2 komşu)
    Gecmis g{ciftYap(no(9), no(1)), ciftYap(no(9), no(2))};
    Rastgele r(5);
    int c = -1;
    TEST_ASSERT_EQUAL_INT(3, koltukSec(y, s, no(9), g, r, &c));
    TEST_ASSERT_EQUAL_INT(1, c);
}

// Aynı tohum aynı koltuğu, geçmiş yokken tüm boş koltuklar seçilebilir (ilk sınav rastgele)
void test_tekrarlanabilir_ve_rastgele() {
    Salon s{6, 8};
    Yerlesim y(48);
    Rastgele a(77), b(77);
    TEST_ASSERT_EQUAL_INT(koltukSec(y, s, no(1), {}, a), koltukSec(y, s, no(1), {}, b));
    std::set<int> gorulen;
    for (uint32_t t = 1; t <= 2000; t++) { Rastgele r(t); gorulen.insert(koltukSec(y, s, no(1), {}, r)); }
    TEST_ASSERT_EQUAL_INT(48, (int)gorulen.size());
}

// Dolu salonda komşu çifti sayısı R(C−1) + C(R−1)
void test_komsu_ciftleri() {
    Salon s{6, 8};
    Yerlesim y(48);
    for (int k = 0; k < 48; k++) y[k] = no(k + 1);
    TEST_ASSERT_EQUAL_INT(6 * 7 + 8 * 5, (int)komsuCiftleri(y, s).size());
    TEST_ASSERT_EQUAL_INT(0, toplamCakisma(y, s, {}));
}

// İstatistik: 6×8 salon, 30 öğrenci, 5 ardışık sınav (geçmiş birikir), 200 tohum → her sınavda 0 çakışma
void test_coklu_sinav_istatistik() {
    Salon s{6, 8};
    int toplam = 0;
    for (uint32_t tohum = 1; tohum <= 200; tohum++) {
        Rastgele r(tohum);
        Gecmis g;
        for (int sinav = 0; sinav < 5; sinav++) {
            Yerlesim y(48);
            std::vector<int> sira;
            for (int i = 1; i <= 30; i++) sira.push_back(i);
            for (int i = 29; i > 0; i--) std::swap(sira[i], sira[r.aralik(i + 1)]);   // rastgele geliş sırası
            for (int i : sira) y[koltukSec(y, s, no(i), g, r)] = no(i);
            toplam += toplamCakisma(y, s, g);
            for (auto& c : komsuCiftleri(y, s)) g.insert(c);
        }
    }
    TEST_ASSERT_EQUAL_INT(0, toplam);
}

// Plan: her öğrenci tam bir kez, koltuklar tekil; fazla öğrenci plana girmez
void test_plan_gecerli() {
    Salon s{5, 6};
    std::vector<std::string> o;
    for (int i = 1; i <= 25; i++) o.push_back(no(i));
    Rastgele r(3);
    Yerlesim y = planOlustur(o, s, {}, r);
    std::set<std::string> gorulen;
    int dolu = 0;
    for (auto& x : y) if (!x.empty()) { gorulen.insert(x); dolu++; }
    TEST_ASSERT_EQUAL_INT(25, dolu);
    TEST_ASSERT_EQUAL_INT(25, (int)gorulen.size());
    // 40 öğrenci, 30 koltuk → 30'u plana girer
    for (int i = 26; i <= 40; i++) o.push_back(no(i));
    Yerlesim y2 = planOlustur(o, s, {}, r);
    dolu = 0;
    for (auto& x : y2) dolu += !x.empty();
    TEST_ASSERT_EQUAL_INT(30, dolu);
}

// İlk sınav (geçmiş boş): plan rastgele — farklı tohumlar farklı yerleşim, aynı tohum aynı
void test_plan_ilk_sinav_rastgele() {
    Salon s{6, 8};
    std::vector<std::string> o;
    for (int i = 1; i <= 48; i++) o.push_back(no(i));
    Rastgele a(1), b(1), c(2);
    Yerlesim ya = planOlustur(o, s, {}, a), yb = planOlustur(o, s, {}, b), yc = planOlustur(o, s, {}, c);
    TEST_ASSERT_TRUE(ya == yb);
    TEST_ASSERT_FALSE(ya == yc);
    // öğrenci 1'in koltuğu 300 tohumda en az 40 farklı koltuğa düşer
    std::set<int> koltuk;
    for (uint32_t t = 1; t <= 300; t++) {
        Rastgele r(t);
        Yerlesim y = planOlustur(o, s, {}, r);
        for (int k = 0; k < 48; k++) if (y[k] == no(1)) koltuk.insert(k);
    }
    TEST_ASSERT_TRUE(koltuk.size() >= 40);
}

// Tam dolu salon (48/48), 6 ardışık sınav, 50 tohum: plan her sınavda 0 çakışma
void test_plan_tam_dolu_salon() {
    Salon s{6, 8};
    std::vector<std::string> o;
    for (int i = 1; i <= 48; i++) o.push_back(no(i));
    int toplam = 0;
    for (uint32_t t = 1; t <= 50; t++) {
        Rastgele r(t);
        Gecmis g;
        for (int e = 0; e < 6; e++) {
            Yerlesim y = planOlustur(o, s, g, r, 3000);
            toplam += toplamCakisma(y, s, g);
            for (auto& c : komsuCiftleri(y, s)) g.insert(c);
        }
    }
    TEST_ASSERT_EQUAL_INT(0, toplam);
}

// Çözümsüz durum: 1×3 salon, 3 öğrenci, herkes herkesle önceden komşu → plan sonlanır, en az çakışmayı (2) döner
void test_plan_cozumsuz() {
    Salon s{1, 3};
    std::vector<std::string> o{no(1), no(2), no(3)};
    Gecmis g{ciftYap(no(1), no(2)), ciftYap(no(1), no(3)), ciftYap(no(2), no(3))};
    Rastgele r(9);
    int adim = 0;
    Yerlesim y = planOlustur(o, s, g, r, 500, &adim);
    TEST_ASSERT_EQUAL_INT(500, adim);
    TEST_ASSERT_EQUAL_INT(2, toplamCakisma(y, s, g));
}

// Matrisli plan = kümeli plan (aynı tohum); çakışma çıktısı doğru
void test_plan_matris_esdeger() {
    Salon s{5, 6};
    std::vector<std::string> o;
    for (int i = 1; i <= 30; i++) o.push_back(no(i));
    Gecmis g;
    Rastgele r0(4);
    Yerlesim ilk = planOlustur(o, s, {}, r0);
    for (auto& c : komsuCiftleri(ilk, s)) g.insert(c);
    std::vector<uint8_t> m(30 * 30, 0);
    for (int a = 0; a < 30; a++)
        for (int b = 0; b < 30; b++) m[a * 30 + b] = g.count(ciftYap(o[a], o[b])) ? 1 : 0;
    Rastgele a(9), b(9);
    int cak = -1;
    Yerlesim y1 = planOlustur(o, s, g, a, 3000);
    Yerlesim y2 = planOlusturMatris(o, s, m, b, 3000, nullptr, &cak);
    TEST_ASSERT_TRUE(y1 == y2);
    TEST_ASSERT_EQUAL_INT(toplamCakisma(y2, s, g), cak);
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_koltuk_adlari);
    RUN_TEST(test_komsular);
    RUN_TEST(test_cift_ve_cakisma);
    RUN_TEST(test_salon_dolu);
    RUN_TEST(test_tek_uygun_koltuk);
    RUN_TEST(test_en_az_cakisma);
    RUN_TEST(test_tekrarlanabilir_ve_rastgele);
    RUN_TEST(test_komsu_ciftleri);
    RUN_TEST(test_coklu_sinav_istatistik);
    RUN_TEST(test_plan_gecerli);
    RUN_TEST(test_plan_ilk_sinav_rastgele);
    RUN_TEST(test_plan_tam_dolu_salon);
    RUN_TEST(test_plan_cozumsuz);
    RUN_TEST(test_plan_matris_esdeger);
    return UNITY_END();
}
