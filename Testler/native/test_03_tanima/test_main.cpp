// test_03_tanima — Adım 3: hafızadaki parmak izleriyle karşılaştırma (sensör araması + şablon tablosu).
#include <unity.h>
#include <string>
#include "bellek_depo.h"
#include "cihaz.h"
#include "sahte_geri_bildirim.h"
#include "sahte_sensor.h"
#include "tanima.h"

using namespace cekirdek;

void setUp() {}
void tearDown() {}

// Sensöre doğrudan şablon kaydeder (iki okutma + model + store) ve tabloya yazar
static void dogrudanKaydet(SahteSensor& s, Veri& v, int id, int parmak, const std::string& numara,
                           const std::string& ad, const std::string& soyad) {
    s.parmakKoy(parmak);
    s.goruntuAl(); s.ozellikCikar(1);
    s.goruntuAl(); s.ozellikCikar(2);
    s.modelOlustur();
    s.modelKaydet(id);
    s.parmakKaldir();
    v.sablonEkle({id, numara, ad, soyad});
}

// Parmağı okutup tampon 1'e özellik çıkarır (ParmakOkuyucu HAZIR olayının yaptığı)
static void okut(SahteSensor& s, int parmak) {
    s.parmakKoy(parmak);
    s.goruntuAl();
    s.ozellikCikar(1);
    s.parmakKaldir();
}

struct Ortam {
    SahteSensor s{162, 5};
    BellekDepo d;
    Veri v{d};
    Ortam() {
        dogrudanKaydet(s, v, 1, 1001, "99011001", "Ahmet", "Yılmaz");
        dogrudanKaydet(s, v, 2, 1002, "99011002", "Ayşe", "Demir");
        dogrudanKaydet(s, v, 7, 1007, "99011007", "Emre", "Öztürk");
    }
};

// Kayıtlı parmak doğru öğrenciye eşlenir
void test_kayitli_parmak_taninir() {
    Ortam o;
    okut(o.s, 1007);
    TanimaSonucu t = tani(o.s, o.v);
    TEST_ASSERT_EQUAL(TanimaKod::TANINDI, t.kod);
    TEST_ASSERT_EQUAL_INT(7, t.sablon_id);
    TEST_ASSERT_EQUAL_STRING("99011007", t.ogrenci.numara.c_str());
    TEST_ASSERT_EQUAL_STRING("Emre Öztürk", t.ogrenci.adSoyad().c_str());
    TEST_ASSERT_TRUE(t.skor > 0);
}

// Kayıtsız parmak tanınmaz
void test_kayitsiz_parmak() {
    Ortam o;
    okut(o.s, 5555);
    TEST_ASSERT_EQUAL(TanimaKod::TANINMADI, tani(o.s, o.v).kod);
}

// Sensörde var ama tabloda sahibi yok → SAHIPSIZ_SABLON (tanınmış sayılmaz)
void test_sahipsiz_sablon() {
    Ortam o;
    o.s.parmakKoy(3003); o.s.goruntuAl(); o.s.ozellikCikar(1); o.s.goruntuAl(); o.s.ozellikCikar(2);
    o.s.modelOlustur(); o.s.modelKaydet(9);   // tabloya yazılmadı
    okut(o.s, 3003);
    TanimaSonucu t = tani(o.s, o.v);
    TEST_ASSERT_EQUAL(TanimaKod::SAHIPSIZ_SABLON, t.kod);
    TEST_ASSERT_EQUAL_INT(9, t.sablon_id);
}

// Sensör kopuksa SENSOR_HATASI
void test_sensor_hatasi() {
    Ortam o;
    okut(o.s, 1001);
    o.s.bagli(false);
    TEST_ASSERT_EQUAL(TanimaKod::SENSOR_HATASI, tani(o.s, o.v).kod);
}

// Ders listesi kontrolü
void test_derse_kayitli() {
    BellekDepo d;
    Veri v(d);
    v.dersEkle({"BLM4021", "Gömülü Sistemler"}, {{0, "99011001", "Ahmet", "Yılmaz"}});
    TEST_ASSERT_TRUE(derseKayitli(v, "BLM4021", "99011001"));
    TEST_ASSERT_FALSE(derseKayitli(v, "BLM4021", "99011002"));
    TEST_ASSERT_FALSE(derseKayitli(v, "YOK", "99011001"));
}

// 40 kayıtlı parmak × 5 okutma: hepsi doğru kişiye (gürültüsüz)
void test_toplu_dogruluk() {
    SahteSensor s(162, 11);
    BellekDepo d;
    Veri v(d);
    for (int i = 1; i <= 40; i++) dogrudanKaydet(s, v, i, 2000 + i, std::to_string(99011000 + i), "Ad", "Soyad");
    int dogru = 0;
    for (int tur = 0; tur < 5; tur++)
        for (int i = 1; i <= 40; i++) {
            okut(s, 2000 + i);
            TanimaSonucu t = tani(s, v);
            if (t.kod == TanimaKod::TANINDI && t.ogrenci.numara == std::to_string(99011000 + i)) dogru++;
        }
    TEST_ASSERT_EQUAL_INT(200, dogru);
}

// Cihaz bekleme modunda: okutma → tanıma olayı + ekranda ad/numara, yeşil; kayıtsız → kırmızı yanıp söner + alarm
void test_cihaz_bekleme_tanima() {
    SahteSensor s(162, 3);
    BellekDepo d;
    SahteGeriBildirim gb;
    Cihaz c(s, gb, d);
    dogrudanKaydet(s, c.veri(), 1, 1001, "99011001", "Ahmet", "Yılmaz");
    uint32_t ms = 0;
    c.baslat(ms, 1796389200);
    auto okutCihaz = [&](int p) {
        s.parmakKoy(p);
        for (int i = 0; i < 50; i++) c.adim(ms += 10, 1796389200);
        s.parmakKaldir();
        for (int i = 0; i < 30; i++) c.adim(ms += 10, 1796389200);
    };
    okutCihaz(1001);
    const Mesaj* m = nullptr;
    for (auto& k : gb.gecmis) if (k.m.satir[2] == "EŞLEŞME VAR") m = &k.m;
    TEST_ASSERT_NOT_NULL(m);
    TEST_ASSERT_EQUAL_STRING("Ahmet Yılmaz", m->satir[0].c_str());
    TEST_ASSERT_EQUAL_STRING("99011001", m->satir[1].c_str());
    TEST_ASSERT_EQUAL(Renk::YESIL, m->renk);
    TEST_ASSERT_EQUAL_STRING("TANINDI", c.olaylar().back().durum.c_str());
    okutCihaz(4444);
    m = nullptr;
    for (auto& k : gb.gecmis) if (k.m.satir[0] == "EŞLEŞME YOK") m = &k.m;
    TEST_ASSERT_NOT_NULL(m);
    TEST_ASSERT_EQUAL(Renk::KIRMIZI, m->renk);
    TEST_ASSERT_EQUAL(LedDesen::YANIP_SONME, m->led);
    TEST_ASSERT_EQUAL(BipDesen::ALARM, m->bip);
    TEST_ASSERT_EQUAL_STRING("TANINMADI", c.olaylar().back().durum.c_str());
}

// Sahte sensörün yanlış eşleşme modeli: kayıtlı parmak da (düşük olasılıkla) başka şablonla eşleşebilir
void test_yanlis_kisi_modeli() {
    SahteSensor s(162, 21);
    BellekDepo d;
    Veri v(d);
    for (int i = 1; i <= 10; i++) dogrudanKaydet(s, v, i, 3000 + i, std::to_string(99011000 + i), "A", "B");
    s.yanlisKabulOrani(0.2);
    int yanlis = 0;
    for (int k = 0; k < 500; k++) {
        okut(s, 3001);
        TanimaSonucu t = tani(s, v);
        if (t.kod == TanimaKod::TANINDI && t.sablon_id != 1) yanlis++;
    }
    TEST_ASSERT_INT_WITHIN(35, 100, yanlis);   // ≈ %20
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_kayitli_parmak_taninir);
    RUN_TEST(test_kayitsiz_parmak);
    RUN_TEST(test_sahipsiz_sablon);
    RUN_TEST(test_sensor_hatasi);
    RUN_TEST(test_derse_kayitli);
    RUN_TEST(test_toplu_dogruluk);
    RUN_TEST(test_cihaz_bekleme_tanima);
    RUN_TEST(test_yanlis_kisi_modeli);
    return UNITY_END();
}
