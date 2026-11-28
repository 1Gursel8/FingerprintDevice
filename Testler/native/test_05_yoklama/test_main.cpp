// test_05_yoklama — Adım 5: Ders Yoklama Modu (15/15 dk kuralı, devamsızlık, dosyalar, kapanış, yeniden başlatma).
#include <unity.h>
#include <string>
#include "bellek_depo.h"
#include "cihaz.h"
#include "csv.h"
#include "ders_yoklama.h"
#include "sahte_geri_bildirim.h"
#include "sahte_sensor.h"

using namespace cekirdek;

void setUp() {}
void tearDown() {}

static const int64_t T13 = 1796389200;   // 2026-12-04 13:00:00

// Kural sınırları (saniye)
void test_kural_sinirlari() {
    TEST_ASSERT_EQUAL(YoklamaDurumu::GELDI, yoklamaKurali(-300));        // başlangıçtan 5 dk önce
    TEST_ASSERT_EQUAL(YoklamaDurumu::GELDI, yoklamaKurali(0));
    TEST_ASSERT_EQUAL(YoklamaDurumu::GELDI, yoklamaKurali(15 * 60 - 1));  // 14:59
    TEST_ASSERT_EQUAL(YoklamaDurumu::GEC_GELDI, yoklamaKurali(15 * 60));  // 15:00
    TEST_ASSERT_EQUAL(YoklamaDurumu::GEC_GELDI, yoklamaKurali(30 * 60 - 1));
    TEST_ASSERT_EQUAL(YoklamaDurumu::GELMEDI, yoklamaKurali(30 * 60));    // 30:00 kapalı
    TEST_ASSERT_EQUAL_FLOAT(0.0, devamsizlikDegeri(YoklamaDurumu::GELDI));
    TEST_ASSERT_EQUAL_FLOAT(0.5, devamsizlikDegeri(YoklamaDurumu::GEC_GELDI));
    TEST_ASSERT_EQUAL_FLOAT(1.0, devamsizlikDegeri(YoklamaDurumu::GELMEDI));
}

// Düzenek: 4 öğrencili ders, şablonlar doğrudan; cihaz + sanal saat
struct Duzenek {
    SahteSensor sensor{162, 2};
    BellekDepo depo;
    SahteGeriBildirim gb;
    Cihaz cihaz{sensor, gb, depo};
    uint32_t ms = 0;
    int64_t simdi = T13 - 120;
    Duzenek(bool baslat = true) {
        cihaz.komut(R"({"komut":"ders_ekle","kod":"BLM4021","ad":"Gömülü Sistemler","ogrenciler":[
          {"numara":"99011001","ad":"Ahmet","soyad":"Yılmaz"},{"numara":"99011002","ad":"Ayşe","soyad":"Demir"},
          {"numara":"99011003","ad":"Mehmet","soyad":"Kaya"},{"numara":"99011004","ad":"Zeynep","soyad":"Şahin"}]})",
                    ms, simdi);
        cihaz.komut(R"({"komut":"ders_ekle","kod":"BLM3011","ad":"Mikroişlemciler","ogrenciler":[
          {"numara":"99011031","ad":"Melis","soyad":"Bozkurt"}]})", ms, simdi);
        for (int i = 1; i <= 4; i++) sablon(i, 1000 + i, "9901100" + std::to_string(i));
        sablon(31, 1031, "99011031");
        if (baslat) cihaz.baslat(ms, simdi);
    }
    void sablon(int id, int parmak, const std::string& numara) {
        sensor.parmakKoy(parmak); sensor.goruntuAl(); sensor.ozellikCikar(1); sensor.goruntuAl(); sensor.ozellikCikar(2);
        sensor.modelOlustur(); sensor.modelKaydet(id); sensor.parmakKaldir();
        cihaz.veri().sablonEkle({id, numara, "x", "y"});
    }
    void ilerle(int64_t sn) { for (int64_t i = 0; i < sn * 10; i++) { ms += 100; if (i % 10 == 9) simdi++; cihaz.adim(ms, simdi); } }
    void saateGit(int64_t hedef) { while (simdi < hedef) ilerle(1); }
    void okut(int parmak) { sensor.parmakKoy(parmak); ilerle(1); sensor.parmakKaldir(); ilerle(1); }
    std::string komut(const std::string& j) { return cihaz.komut(j, ms, simdi); }
    Satir satir(const std::string& yol, const std::string& numara) {
        std::string s; depo.oku(yol, s);
        for (auto& x : csvCoz(s)) if (!x.empty() && x[0] == numara) return x;
        return {};
    }
    std::string sonDurum() { return cihaz.olaylar().back().durum; }
};

// Başlatma: tablo dosyası ders klasöründe, başlangıç saatine göre adlandırılır, herkes BEKLENIYOR
void test_baslat_dosya() {
    Duzenek d;
    std::string r = d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    TEST_ASSERT_TRUE(r.find("true") != std::string::npos);
    TEST_ASSERT_EQUAL(Mod::DERS, d.cihaz.mod());
    TEST_ASSERT_EQUAL_STRING("/BLM4021/yoklama_20261204_1300.csv", d.cihaz.yoklama().dosya().c_str());
    TEST_ASSERT_EQUAL_STRING("BEKLENIYOR", d.satir(d.cihaz.yoklama().dosya(), "99011003")[3].c_str());
    TEST_ASSERT_TRUE(d.depo.var("/oturum.json"));
}

// Tam senaryo: önce gelen, zamanında, geç, kapalı, ders dışı, iki kez okutma; 30. dk otomatik kapanış
void test_ders_senaryosu() {
    Duzenek d;
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    const std::string dosya = d.cihaz.yoklama().dosya();
    d.okut(1001);                                  // 12:58 → GELDİ
    TEST_ASSERT_EQUAL_STRING("GELDI", d.sonDurum().c_str());
    d.saateGit(T13 + 14 * 60 + 50);
    d.okut(1002);                                  // 13:14:5x → GELDİ
    TEST_ASSERT_EQUAL_STRING("GELDI", d.sonDurum().c_str());
    d.okut(1002);                                  // ikinci okutma
    TEST_ASSERT_EQUAL_STRING("ZATEN_VAR", d.sonDurum().c_str());
    d.saateGit(T13 + 16 * 60);
    d.okut(1003);                                  // 13:16 → GEÇ
    TEST_ASSERT_EQUAL_STRING("GEC_GELDI", d.sonDurum().c_str());
    TEST_ASSERT_EQUAL(Renk::SARI, d.cihaz.ekran().renk);
    d.okut(1031);                                  // başka dersin öğrencisi
    TEST_ASSERT_EQUAL_STRING("DERSTE_YOK", d.sonDurum().c_str());
    d.okut(7777);                                  // kayıtsız parmak
    TEST_ASSERT_EQUAL_STRING("TANINMADI", d.sonDurum().c_str());
    // dosya canlı güncel
    TEST_ASSERT_EQUAL_STRING("GELDI", d.satir(dosya, "99011001")[3].c_str());
    TEST_ASSERT_EQUAL_STRING("0.5", d.satir(dosya, "99011003")[5].c_str());
    TEST_ASSERT_EQUAL_STRING("BEKLENIYOR", d.satir(dosya, "99011004")[3].c_str());
    // 30. dakika: otomatik kapanış
    d.saateGit(T13 + 30 * 60 + 2);
    TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
    TEST_ASSERT_EQUAL_STRING("GELMEDI", d.satir(dosya, "99011004")[3].c_str());
    TEST_ASSERT_EQUAL_STRING("1", d.satir(dosya, "99011004")[5].c_str());
    TEST_ASSERT_FALSE(d.depo.var("/oturum.json"));
    // devamsızlık toplamı
    auto s4 = d.satir("/BLM4021/devamsizlik.csv", "99011004");
    TEST_ASSERT_EQUAL_STRING("1", s4[3].c_str());
    TEST_ASSERT_EQUAL_STRING("0.5", d.satir("/BLM4021/devamsizlik.csv", "99011003")[3].c_str());
}

// Ekran: GELDİ yeşil, öğrenci adı ve numarası
void test_geldi_ekran() {
    Duzenek d;
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    d.saateGit(T13 + 60);
    d.okut(1004);
    bool goruldu = false;
    for (auto& k : d.gb.gecmis)
        if (k.m.satir[2] == "GELDİ" && k.m.satir[1] == "99011004" && k.m.renk == Renk::YESIL) goruldu = true;
    TEST_ASSERT_TRUE(goruldu);
}

// İki oturum: devamsızlık toplanır (0 + 0,5; 1 + 1)
void test_devamsizlik_birikir() {
    Duzenek d;
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    d.saateGit(T13 + 20 * 60);
    d.okut(1001);                                   // GEÇ
    d.komut(R"({"komut":"oturum_bitir"})");
    d.saateGit(T13 + 2 * 3600 - 5 * 60);   // 14:55: ikinci ders yaklaşınca başlatılır
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 15:00"})");
    d.saateGit(T13 + 2 * 3600 + 20 * 60);
    d.okut(1001);                                   // GEÇ
    d.komut(R"({"komut":"oturum_bitir"})");
    auto s1 = d.satir("/BLM4021/devamsizlik.csv", "99011001");
    auto s2 = d.satir("/BLM4021/devamsizlik.csv", "99011002");
    TEST_ASSERT_EQUAL_STRING("1", s1[3].c_str());   // 0,5 + 0,5
    TEST_ASSERT_EQUAL_STRING("2", s1[4].c_str());   // 2 oturum
    TEST_ASSERT_EQUAL_STRING("2", s1[6].c_str());   // 2 geç
    TEST_ASSERT_EQUAL_STRING("2", s2[3].c_str());   // 1 + 1
    TEST_ASSERT_TRUE(d.depo.var("/BLM4021/yoklama_20261204_1300.csv"));
    TEST_ASSERT_TRUE(d.depo.var("/BLM4021/yoklama_20261204_1500.csv"));
}

// Yeniden başlatma: aynı depo ile yeni cihaz → oturum sürer, gelen öğrenci yine ZATEN_VAR
void test_yeniden_baslatma() {
    Duzenek d;
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    d.saateGit(T13 + 60);
    d.okut(1001);
    // "elektrik kesildi": aynı depo ve sensörle yeni cihaz nesnesi
    SahteGeriBildirim gb2;
    Cihaz c2(d.sensor, gb2, d.depo);
    c2.baslat(0, d.simdi);
    TEST_ASSERT_EQUAL(Mod::DERS, c2.mod());
    YoklamaSatiri s;
    TEST_ASSERT_EQUAL(OkutmaKarari::ZATEN_VAR, c2.yoklama().okutma("99011001", d.simdi, s));
    TEST_ASSERT_EQUAL(OkutmaKarari::GELDI, c2.yoklama().okutma("99011002", d.simdi, s));
}

// Mod kuralları: açık yoklama varken ikinci yoklama/kayıt başlatılamaz; olmayan ders reddedilir
void test_mod_kurallari() {
    Duzenek d;
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"yoklama_baslat","ders":"YOK"})").find("false") != std::string::npos);
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"bozuk"})").find("false") != std::string::npos);
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021"})");
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021"})").find("false") != std::string::npos);
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})").find("false") != std::string::npos);
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"oturum_bitir"})").find("true") != std::string::npos);
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"oturum_bitir"})").find("false") != std::string::npos);
}

// Başlangıçtan 15 dk'dan daha önce okutma: "henüz açılmadı", kayıt yazılmaz; 15 dk önce: GELDİ
void test_erken_okutma_siniri() {
    Duzenek d;
    d.simdi = T13 - 25 * 60;   // en fazla 30 dk öncesinden başlatılabilir
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("HENUZ_ACILMADI", d.sonDurum().c_str());
    TEST_ASSERT_EQUAL_STRING("BEKLENIYOR", d.satir(d.cihaz.yoklama().dosya(), "99011001")[3].c_str());
    d.saateGit(T13 - 15 * 60);
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("GELDI", d.sonDurum().c_str());
}

// Aynı ders + aynı başlangıçla ikinci yoklama reddedilir (devamsızlık iki kez sayılmasın)
void test_ayni_yoklama_tekrar() {
    Duzenek d;
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    d.komut(R"({"komut":"oturum_bitir"})");
    std::string r = d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    TEST_ASSERT_TRUE(r.find("zaten alınmış") != std::string::npos);
    TEST_ASSERT_EQUAL_STRING("1", d.satir("/BLM4021/devamsizlik.csv", "99011001")[4].c_str());   // 1 oturum
}

// Başlangıç 30 dk'dan ileride ya da yoklama süresi (30 dk) dolmuşsa oturum başlamaz
void test_baslatma_zaman_siniri() {
    Duzenek d;   // cihaz saati 12:58
    std::string r = d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-05 13:00"})");
    TEST_ASSERT_TRUE(r.find("en fazla 30 dk") != std::string::npos);   // ertesi gün
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:29"})")
                         .find("false") != std::string::npos);            // 31 dk sonra
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 12:28"})")
                         .find("dolmuş") != std::string::npos);          // 30 dk önce başlamış
    TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:28"})")
                         .find("true") != std::string::npos);            // tam 30 dk sonra: kabul
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_kural_sinirlari);
    RUN_TEST(test_baslat_dosya);
    RUN_TEST(test_ders_senaryosu);
    RUN_TEST(test_geldi_ekran);
    RUN_TEST(test_devamsizlik_birikir);
    RUN_TEST(test_yeniden_baslatma);
    RUN_TEST(test_mod_kurallari);
    RUN_TEST(test_erken_okutma_siniri);
    RUN_TEST(test_ayni_yoklama_tekrar);
    RUN_TEST(test_baslatma_zaman_siniri);
    return UNITY_END();
}
