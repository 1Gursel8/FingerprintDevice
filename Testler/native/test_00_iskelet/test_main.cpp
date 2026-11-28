// test_00_iskelet — Adım 0: çekirdek yardımcıları (zaman, CSV, depo, rastgele, sahte sensör) doğru mu?
#include <unity.h>
#include "zaman.h"
#include "csv.h"
#include "bellek_depo.h"
#include "rastgele.h"
#include "sahte_sensor.h"

using namespace cekirdek;

void setUp() {}
void tearDown() {}

// 2026-12-04 13:05:09 ↔ epoch dönüşümü iki yönde tutarlı
void test_zaman_donusum() {
    TarihSaat t{2026, 12, 4, 13, 5, 9};
    int64_t e = epochYap(t);
    TEST_ASSERT_EQUAL_INT64(1796389509LL, e);
    TEST_ASSERT_EQUAL_STRING("2026-12-04 13:05:09", tarihSaatMetni(e).c_str());
    TEST_ASSERT_EQUAL_STRING("13:05", saatMetni(e).c_str());
    TEST_ASSERT_EQUAL_STRING("20261204_1305", dosyaDamgasi(e).c_str());
}

// Artık yıl ve ay sınırları: 1970'ten 2100'e her gün ileri-geri dönüşüm
void test_zaman_tum_gunler() {
    for (int64_t gun = 0; gun < 47500; gun += 1) {
        int64_t e = gun * 86400 + 3723;
        TEST_ASSERT_EQUAL_INT64(e, epochYap(tarihSaat(e)));
    }
    TarihSaat s = tarihSaat(epochYap({2028, 2, 29, 0, 0, 0}));
    TEST_ASSERT_EQUAL_INT(29, s.gun);
}

void test_zaman_metin_cozme() {
    int64_t e = 0;
    TEST_ASSERT_TRUE(metindenEpoch("2026-12-04 13:05", e));
    TEST_ASSERT_EQUAL_STRING("2026-12-04 13:05:00", tarihSaatMetni(e).c_str());
    TEST_ASSERT_TRUE(metindenEpoch("2026-12-04T13:05:30", e));
    TEST_ASSERT_EQUAL_STRING("2026-12-04 13:05:30", tarihSaatMetni(e).c_str());
    TEST_ASSERT_FALSE(metindenEpoch("04.12.2026 13:05", e));
    TEST_ASSERT_FALSE(metindenEpoch("2026-13-04 13:05", e));
}

// CSV: Türkçe harfler, boş alan, BOM ve \r\n
void test_csv() {
    std::string icerik = "\xEF\xBB\xBFnumara;ad;soyad\r\n99011004;Zeynep;Şahin\n99011005;;Çelik\n\n";
    auto s = csvCoz(icerik);
    TEST_ASSERT_EQUAL_INT(3, (int)s.size());
    TEST_ASSERT_EQUAL_STRING("Şahin", s[1][2].c_str());
    TEST_ASSERT_EQUAL_STRING("", s[2][1].c_str());
    TEST_ASSERT_EQUAL_STRING("numara;ad;soyad\n99011004;Zeynep;Şahin\n99011005;;Çelik\n", csvYaz(s).c_str());
    TEST_ASSERT_EQUAL_STRING("Ali Veli", alanTemizle("  Ali; Veli\n").c_str());
}

void test_bellek_depo() {
    BellekDepo d;
    d.yaz("/dersler.csv", "kod;ad\n");
    d.ekle("/dersler.csv", "BLM4021;Gömülü Sistemler\n");
    d.yaz("/BLM4021/ogrenciler.csv", "x");
    std::string s;
    TEST_ASSERT_TRUE(d.oku("/dersler.csv", s));
    TEST_ASSERT_EQUAL_STRING("kod;ad\nBLM4021;Gömülü Sistemler\n", s.c_str());
    TEST_ASSERT_EQUAL_INT(1, (int)d.listele("/").size());
    TEST_ASSERT_EQUAL_INT(1, (int)d.listele("/BLM4021").size());
    std::vector<std::string> satirlar;
    d.yaz("/x.csv", "a;b\r\n\nc;d\n");
    TEST_ASSERT_TRUE(d.satirlariOku("/x.csv", [&](const std::string& s) { satirlar.push_back(s); }));
    TEST_ASSERT_EQUAL_INT(2, (int)satirlar.size());   // boş satır atlanır, \r temizlenir
    TEST_ASSERT_EQUAL_STRING("c;d", satirlar[1].c_str());
    TEST_ASSERT_FALSE(d.satirlariOku("/yok.csv", [](const std::string&) {}));
    TEST_ASSERT_TRUE(d.sil("/BLM4021/ogrenciler.csv"));
    TEST_ASSERT_FALSE(d.var("/BLM4021/ogrenciler.csv"));
}

// Aynı tohum aynı diziyi verir; aralık sınırı aşılmaz
void test_rastgele() {
    Rastgele a(7), b(7);
    for (int i = 0; i < 1000; i++) TEST_ASSERT_EQUAL_UINT32(a.sonraki(), b.sonraki());
    for (int i = 0; i < 1000; i++) TEST_ASSERT_TRUE(a.aralik(48) < 48);
}

// Sahte sensör AS608 gibi davranır: kayıt (iki okutma + model + store) ve arama
void test_sahte_sensor_temel() {
    SahteSensor s(162, 1);
    TEST_ASSERT_TRUE(s.baslat());
    TEST_ASSERT_EQUAL(SensorKod::PARMAK_YOK, s.goruntuAl());
    s.parmakKoy(1001);
    TEST_ASSERT_EQUAL(SensorKod::TAMAM, s.goruntuAl());
    TEST_ASSERT_EQUAL(SensorKod::TAMAM, s.ozellikCikar(1));
    TEST_ASSERT_EQUAL(SensorKod::BULUNAMADI, s.ara().kod);
    TEST_ASSERT_EQUAL(SensorKod::TAMAM, s.goruntuAl());
    TEST_ASSERT_EQUAL(SensorKod::TAMAM, s.ozellikCikar(2));
    TEST_ASSERT_EQUAL(SensorKod::TAMAM, s.modelOlustur());
    TEST_ASSERT_EQUAL(SensorKod::TAMAM, s.modelKaydet(5));
    TEST_ASSERT_EQUAL_INT(1, s.sablonSayisi());
    s.goruntuAl(); s.ozellikCikar(1);
    AramaSonucu a = s.ara();
    TEST_ASSERT_EQUAL(SensorKod::TAMAM, a.kod);
    TEST_ASSERT_EQUAL_INT(5, a.sablon_id);
    // farklı parmak: model uyuşmaz
    s.parmakKoy(2002); s.goruntuAl(); s.ozellikCikar(2);
    TEST_ASSERT_EQUAL(SensorKod::UYUSMADI, s.modelOlustur());
    s.bagli(false);
    TEST_ASSERT_EQUAL(SensorKod::ILETISIM_HATASI, s.goruntuAl());
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_zaman_donusum);
    RUN_TEST(test_zaman_tum_gunler);
    RUN_TEST(test_zaman_metin_cozme);
    RUN_TEST(test_csv);
    RUN_TEST(test_bellek_depo);
    RUN_TEST(test_rastgele);
    RUN_TEST(test_sahte_sensor_temel);
    return UNITY_END();
}
