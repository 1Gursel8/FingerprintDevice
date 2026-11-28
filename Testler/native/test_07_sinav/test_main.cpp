// test_07_sinav — Adım 6b: Sınav Modu (−15/+5 penceresi, plandaki koltuk, dosyalar, geçmiş, yeniden başlatma).
#include <unity.h>
#include <set>
#include <string>
#include "bellek_depo.h"
#include "cihaz.h"
#include "csv.h"
#include "sahte_geri_bildirim.h"
#include "sahte_sensor.h"
#include "zaman.h"

using namespace cekirdek;

void setUp() {}
void tearDown() {}

static const int64_t T10 = 1796378400;   // 2026-12-04 10:00:00
static std::string no(int i) { return std::to_string(99011000 + i); }

void test_pencere() {
    TEST_ASSERT_EQUAL(SinavKarari::HENUZ_ACILMADI, sinavPenceresi(-15 * 60 - 1));
    TEST_ASSERT_EQUAL(SinavKarari::GIRDI, sinavPenceresi(-15 * 60));
    TEST_ASSERT_EQUAL(SinavKarari::GIRDI, sinavPenceresi(0));
    TEST_ASSERT_EQUAL(SinavKarari::GIRDI, sinavPenceresi(5 * 60 - 1));
    TEST_ASSERT_EQUAL(SinavKarari::KAPALI, sinavPenceresi(5 * 60));
}

// Düzenek: N öğrencili ders (+1 başka ders öğrencisi), şablonlar doğrudan
struct Duzenek {
    SahteSensor sensor{162, 4};
    BellekDepo depo;
    SahteGeriBildirim gb;
    Cihaz cihaz{sensor, gb, depo};
    uint32_t ms = 0;
    int64_t simdi = T10 - 30 * 60;
    explicit Duzenek(int n = 12) {
        std::string j = R"({"komut":"ders_ekle","kod":"BLM4021","ad":"Gömülü Sistemler","ogrenciler":[)";
        for (int i = 1; i <= n; i++) j += std::string(i > 1 ? "," : "") + R"({"numara":")" + no(i) + R"(","ad":"A","soyad":"B"})";
        cihaz.komut(j + "]}", ms, simdi);
        cihaz.komut(R"({"komut":"ders_ekle","kod":"BLM3011","ad":"M","ogrenciler":[{"numara":"99011099","ad":"X","soyad":"Y"}]})", ms, simdi);
        for (int i = 1; i <= n; i++) sablon(i, 1000 + i, no(i));
        sablon(99, 1099, "99011099");
        cihaz.tohumKaynagi([] { return 12345u; });
        cihaz.baslat(ms, simdi);
    }
    void sablon(int id, int parmak, const std::string& numara) {
        sensor.parmakKoy(parmak); sensor.goruntuAl(); sensor.ozellikCikar(1); sensor.goruntuAl(); sensor.ozellikCikar(2);
        sensor.modelOlustur(); sensor.modelKaydet(id); sensor.parmakKaldir();
        cihaz.veri().sablonEkle({id, numara, "A", "B"});
    }
    void ilerle(int64_t sn) { for (int64_t i = 0; i < sn * 10; i++) { ms += 100; if (i % 10 == 9) simdi++; cihaz.adim(ms, simdi); } }
    void saateGit(int64_t hedef) { while (simdi < hedef) ilerle(1); }
    void okut(int parmak) { sensor.parmakKoy(parmak); ilerle(1); sensor.parmakKaldir(); ilerle(1); }
    std::string komut(const std::string& j) { return cihaz.komut(j, ms, simdi); }
    const Olay& son() { return cihaz.olaylar().back(); }
    std::string dosya(const std::string& yol) { std::string s; depo.oku(yol, s); return s; }
};

static const char* BASLAT = R"({"komut":"sinav_baslat","ders":"BLM4021","baslangic":"2026-12-04 10:00","satir":3,"sutun":5})";

// Başlatma: plan dosyası, tablo, oturum.json; salon sınırları
void test_baslat() {
    Duzenek d;
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"sinav_baslat","ders":"BLM4021","satir":0,"sutun":5})").find("false") != std::string::npos);
    TEST_ASSERT_TRUE(d.komut(BASLAT).find("true") != std::string::npos);
    TEST_ASSERT_EQUAL(Mod::SINAV, d.cihaz.mod());
    TEST_ASSERT_TRUE(d.depo.var("/BLM4021/sinav_20261204_1000.csv"));
    auto plan = csvCoz(d.dosya("/BLM4021/sinav_20261204_1000_plan.csv"));
    TEST_ASSERT_EQUAL_INT(13, (int)plan.size());   // başlık + 12 öğrenci
    std::set<std::string> koltuk;
    for (size_t i = 1; i < plan.size(); i++) koltuk.insert(plan[i][0]);
    TEST_ASSERT_EQUAL_INT(12, (int)koltuk.size());
    TEST_ASSERT_TRUE(d.dosya("/oturum.json").find("\"satir\":3") != std::string::npos);
}

// Senaryo: erken (açılmadı), giriş (koltuk), tekrar (aynı koltuk), başka ders, +5'te kapanış, geç kalan
void test_sinav_senaryosu() {
    Duzenek d;
    d.komut(BASLAT);
    d.saateGit(T10 - 20 * 60);
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("HENUZ_ACILMADI", d.son().durum.c_str());
    d.saateGit(T10 - 10 * 60);
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("GIRDI", d.son().durum.c_str());
    std::string koltuk = d.son().koltuk;
    TEST_ASSERT_TRUE(koltuk.size() >= 2);
    TEST_ASSERT_EQUAL_STRING(koltuk.c_str(), d.cihaz.ekran().buyuk.c_str());   // OLED'de büyük punto koltuk
    TEST_ASSERT_EQUAL(Renk::YESIL, d.cihaz.ekran().renk);
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("ZATEN_VAR", d.son().durum.c_str());
    TEST_ASSERT_EQUAL_STRING(koltuk.c_str(), d.son().koltuk.c_str());
    d.okut(1099);
    TEST_ASSERT_EQUAL_STRING("DERSTE_YOK", d.son().durum.c_str());
    for (int i = 2; i <= 8; i++) d.okut(1000 + i);
    d.saateGit(T10 + 4 * 60);
    d.okut(1009);                                     // +4 dk: hâlâ açık
    TEST_ASSERT_EQUAL_STRING("GIRDI", d.son().durum.c_str());
    d.saateGit(T10 + 5 * 60 + 2);                     // kapanış
    TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
    d.okut(1010);                                     // kapandıktan sonra: bekleme modunda tanıma
    TEST_ASSERT_EQUAL_STRING("TANIMA", d.son().tur.c_str());
    auto t = csvCoz(d.dosya("/BLM4021/sinav_20261204_1000.csv"));
    int girdi = 0, gelmedi = 0;
    for (size_t i = 1; i < t.size(); i++) {
        girdi += t[i][3] == "GIRDI";
        gelmedi += t[i][3] == "GELMEDI";
        if (t[i][3] == "GELMEDI") TEST_ASSERT_EQUAL_STRING("", t[i][4].c_str());   // gelmeyenin koltuğu yazılmaz
    }
    TEST_ASSERT_EQUAL_INT(9, girdi);
    TEST_ASSERT_EQUAL_INT(3, gelmedi);
    // geçmiş: 9 oturan öğrencinin komşu çiftleri
    Gecmis g = d.cihaz.sinav().gecmis("BLM4021");
    TEST_ASSERT_EQUAL_INT((int)komsuCiftleri(d.cihaz.sinav().oturan(), d.cihaz.sinav().salon()).size(), (int)g.size());
}

// Ardışık 4 sınav (12 öğrenci, 4×5=20 koltuk): her sınavda oturanlar arasında geçmiş çakışması yok
void test_ardisik_sinavlar_cakismasiz() {
    Duzenek d;
    const char* tarih[] = {"2026-12-04 10:00", "2026-12-11 10:00", "2026-12-18 10:00", "2026-12-25 10:00"};
    for (int e = 0; e < 4; e++) {
        int64_t bas;
        metindenEpoch(tarih[e], bas);
        d.saateGit(bas - 14 * 60);
        Gecmis once = d.cihaz.sinav().gecmis("BLM4021");
        d.komut(std::string(R"({"komut":"sinav_baslat","ders":"BLM4021","baslangic":")") + tarih[e] +
                R"(","satir":4,"sutun":5})");
        TEST_ASSERT_EQUAL(Mod::SINAV, d.cihaz.mod());
        for (int i = 1; i <= 12; i++) d.okut(1000 + i);
        TEST_ASSERT_EQUAL_INT(0, toplamCakisma(d.cihaz.sinav().oturan(), d.cihaz.sinav().salon(), once));
        d.komut(R"({"komut":"oturum_bitir"})");
        TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
    }
}

// Yeniden başlatma: aynı plan, girenler korunur, tekrar okutmada aynı koltuk
void test_yeniden_baslatma() {
    Duzenek d;
    d.komut(BASLAT);
    d.saateGit(T10 - 5 * 60);
    d.okut(1003);
    std::string koltuk = d.son().koltuk;
    SahteGeriBildirim gb2;
    Cihaz c2(d.sensor, gb2, d.depo);
    c2.baslat(0, d.simdi);
    TEST_ASSERT_EQUAL(Mod::SINAV, c2.mod());
    SinavSatiri s;
    TEST_ASSERT_EQUAL(SinavKarari::ZATEN_VAR, c2.sinav().okutma(no(3), d.simdi, s));
    TEST_ASSERT_EQUAL_STRING(koltuk.c_str(), koltukAdi(s.koltuk, c2.sinav().salon()).c_str());
    // diğer öğrencinin koltuğu da ilk plandaki ile aynı
    auto plan = csvCoz(d.dosya("/BLM4021/sinav_20261204_1000_plan.csv"));
    std::string beklenen;
    for (auto& p : plan) if (p.size() >= 2 && p[1] == no(4)) beklenen = p[0];
    TEST_ASSERT_EQUAL(SinavKarari::GIRDI, c2.sinav().okutma(no(4), d.simdi, s));
    TEST_ASSERT_EQUAL_STRING(beklenen.c_str(), koltukAdi(s.koltuk, c2.sinav().salon()).c_str());
}

// Öğrenci sayısı koltuktan fazlaysa sınav BAŞLAMAZ
void test_salon_dolu() {
    Duzenek d(8);
    std::string r = d.komut(R"({"komut":"sinav_baslat","ders":"BLM4021","baslangic":"2026-12-04 10:00","satir":2,"sutun":3})");
    TEST_ASSERT_TRUE(r.find("Koltuk yetersiz: 8 öğrenci, 6 koltuk") != std::string::npos);
    TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
    TEST_ASSERT_FALSE(d.depo.var("/BLM4021/sinav_20261204_1000.csv"));
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"sinav_baslat","ders":"BLM4021","baslangic":"2026-12-04 10:00","satir":2,"sutun":4})")
                         .find("true") != std::string::npos);   // 8 koltuk: tam sığar
}

// Aynı başlangıçla ikinci sınav reddedilir; 30 dk'dan ileri ya da giriş süresi dolmuş başlangıç reddedilir
void test_uyari_ve_tekrar() {
    Duzenek d(8);   // cihaz saati 09:30
    d.komut(R"({"komut":"sinav_baslat","ders":"BLM4021","baslangic":"2026-12-04 10:00","satir":3,"sutun":3})");
    d.komut(R"({"komut":"oturum_bitir"})");
    std::string r2 = d.komut(R"({"komut":"sinav_baslat","ders":"BLM4021","baslangic":"2026-12-04 10:00","satir":3,"sutun":3})");
    TEST_ASSERT_TRUE(r2.find("zaten yapılmış") != std::string::npos);
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"sinav_baslat","ders":"BLM4021","baslangic":"2026-12-05 10:00","satir":3,"sutun":3})")
                         .find("en fazla 30 dk") != std::string::npos);
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"sinav_baslat","ders":"BLM4021","baslangic":"2026-12-04 09:25","satir":3,"sutun":3})")
                         .find("dolmuş") != std::string::npos);
    TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_pencere);
    RUN_TEST(test_baslat);
    RUN_TEST(test_sinav_senaryosu);
    RUN_TEST(test_ardisik_sinavlar_cakismasiz);
    RUN_TEST(test_yeniden_baslatma);
    RUN_TEST(test_salon_dolu);
    RUN_TEST(test_uyari_ve_tekrar);
    return UNITY_END();
}
