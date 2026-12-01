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
    TEST_ASSERT_EQUAL_FLOAT(0.0, devamsizlikDegeri(YoklamaDurumu::GELDI, true));
    TEST_ASSERT_EQUAL_FLOAT(0.5, devamsizlikDegeri(YoklamaDurumu::GELDI, false));       // çıkış okutmadı
    TEST_ASSERT_EQUAL_FLOAT(0.5, devamsizlikDegeri(YoklamaDurumu::GEC_GELDI, true));
    TEST_ASSERT_EQUAL_FLOAT(1.0, devamsizlikDegeri(YoklamaDurumu::GEC_GELDI, false));   // çıkış okutmadı
    TEST_ASSERT_EQUAL_FLOAT(1.0, devamsizlikDegeri(YoklamaDurumu::GELMEDI, false));
    TEST_ASSERT_EQUAL_FLOAT(0.5, devamsizlikDegeri(YoklamaDurumu::YALNIZ_CIKIS, true));  // girişi yok, çıkışı var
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

// Tam senaryo: önce gelen, zamanında, geç, kapalı, ders dışı, iki kez okutma; 30. dk giriş kapanışı,
// çıkış okutmaları, bitişten 10 dk sonra otomatik kapanış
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
    TEST_ASSERT_EQUAL_STRING("", d.satir(dosya, "99011003")[5].c_str());   // çıkışa kadar belli değil
    TEST_ASSERT_EQUAL_STRING("BEKLENIYOR", d.satir(dosya, "99011004")[3].c_str());
    // 30. dakika: yalnız GİRİŞ kapanır, oturum açık kalır
    d.saateGit(T13 + 30 * 60 + 2);
    TEST_ASSERT_EQUAL(Mod::DERS, d.cihaz.mod());
    TEST_ASSERT_TRUE(d.depo.var("/oturum.json"));
    TEST_ASSERT_FALSE(d.depo.var("/BLM4021/devamsizlik.csv"));
    d.okut(1004);                                  // giriş kapandıktan sonra gelen
    TEST_ASSERT_EQUAL_STRING("KAPALI", d.sonDurum().c_str());
    TEST_ASSERT_EQUAL_STRING("GELMEDI", d.satir(dosya, "99011004")[3].c_str());
    // Çıkış: 13:50 bitiş → 13:35'te açılır. 1001 (geldi) ve 1003 (geç) okutur, 1002 (geldi) okutmaz
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("ZATEN_VAR", d.sonDurum().c_str());   // 13:30: çıkış henüz açılmadı
    d.saateGit(T13 + 36 * 60);
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("CIKIS_ALINDI", d.sonDurum().c_str());
    TEST_ASSERT_EQUAL(Renk::YESIL, d.cihaz.ekran().renk);
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("ZATEN_CIKTI", d.sonDurum().c_str());
    d.saateGit(T13 + 58 * 60);                     // bitişten 8 dk sonra: hâlâ açık
    d.okut(1003);
    TEST_ASSERT_EQUAL_STRING("CIKIS_ALINDI", d.sonDurum().c_str());
    TEST_ASSERT_EQUAL_STRING("0", d.satir(dosya, "99011001")[5].c_str());
    TEST_ASSERT_EQUAL_STRING("", d.satir(dosya, "99011002")[5].c_str());
    TEST_ASSERT_EQUAL(Mod::DERS, d.cihaz.mod());
    // Bitişten 10 dk sonra (14:00) otomatik kapanış
    d.saateGit(T13 + 60 * 60 + 2);
    TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
    TEST_ASSERT_EQUAL_STRING("0.5", d.satir(dosya, "99011002")[5].c_str());   // geldi, çıkış yok
    TEST_ASSERT_EQUAL_STRING("0.5", d.satir(dosya, "99011003")[5].c_str());   // geç, çıkış var
    TEST_ASSERT_EQUAL_STRING("13:36", d.satir(dosya, "99011001")[6].substr(0, 5).c_str());
    TEST_ASSERT_EQUAL_STRING("1", d.satir("/BLM4021/devamsizlik.csv", "99011002")[8].c_str());   // cikis_yok
    TEST_ASSERT_EQUAL_STRING("0", d.satir("/BLM4021/devamsizlik.csv", "99011004")[8].c_str());   // gelmeyen sayılmaz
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

// İki oturum: devamsızlık toplanır (geç + çıkış yok = 1, iki kez; gelmedi 1 + 1)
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
    TEST_ASSERT_EQUAL_STRING("2", s1[3].c_str());   // 1 + 1 (geç geldi, çıkış okutmadı)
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

// Çıkış penceresinin sınırları: bitiş −15:00 dahil, bitiş +10:00 hariç
void test_cikis_sinirlari() {
    Duzenek d;
    DersYoklama& y = d.cihaz.yoklama();
    YoklamaSatiri s;
    const int64_t bitis = T13 + 90 * 60;
    TEST_ASSERT_TRUE(y.baslat("BLM4021", T13, 90));
    for (const char* n : {"99011001", "99011002", "99011003"}) y.okutma(n, T13, s);
    TEST_ASSERT_EQUAL(OkutmaKarari::ZATEN_VAR, y.okutma("99011001", bitis - 15 * 60 - 1, s));
    TEST_ASSERT_EQUAL(OkutmaKarari::CIKIS_ALINDI, y.okutma("99011001", bitis - 15 * 60, s));
    TEST_ASSERT_EQUAL_INT64(bitis - 15 * 60, s.cikis);
    TEST_ASSERT_EQUAL(OkutmaKarari::CIKIS_ALINDI, y.okutma("99011002", bitis + 10 * 60 - 1, s));
    TEST_ASSERT_EQUAL(OkutmaKarari::ZATEN_VAR, y.okutma("99011003", bitis + 10 * 60, s));
    TEST_ASSERT_FALSE(y.suresiDoldu(bitis + 10 * 60 - 1));
    TEST_ASSERT_TRUE(y.suresiDoldu(bitis + 10 * 60));
    TEST_ASSERT_EQUAL_INT(2, y.cikanSayisi());
}

// Beş durumun hepsi: devamsızlık dosyasındaki değerler (0 / 0,5 / 0,5 / 1 / 1)
void test_cikis_devamsizlik_tablosu() {
    for (int durum = 0; durum < 5; durum++) {
        Duzenek d;
        DersYoklama& y = d.cihaz.yoklama();
        YoklamaSatiri s;
        y.baslat("BLM4021", T13, 50);
        if (durum < 2) y.okutma("99011001", T13 + 60, s);               // geldi
        else if (durum < 4) y.okutma("99011001", T13 + 20 * 60, s);     // geç
        if (durum == 0 || durum == 2) y.okutma("99011001", T13 + 50 * 60, s);   // çıkış okuttu
        y.kapat();
        const char* beklenen[] = {"0", "0.5", "0.5", "1", "1"};
        TEST_ASSERT_EQUAL_STRING(beklenen[durum], d.satir("/BLM4021/devamsizlik.csv", "99011001")[3].c_str());
        TEST_ASSERT_EQUAL_STRING(beklenen[durum], d.satir(y.dosya(), "99011001")[5].c_str());
    }
}

// Ders süresi 50–300 dk; süre verilmezse 50
void test_ders_suresi_siniri() {
    Duzenek d;
    auto baslat = [&](int sure) {
        return d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00","sure_dk":)" +
                       std::to_string(sure) + "}");
    };
    TEST_ASSERT_TRUE(baslat(49).find("50–300") != std::string::npos);
    TEST_ASSERT_TRUE(baslat(301).find("50–300") != std::string::npos);
    TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
    TEST_ASSERT_TRUE(baslat(110).find("14:35–15:00") != std::string::npos);   // bitiş 14:50 → çıkış 14:35–15:00
    TEST_ASSERT_EQUAL_INT64(T13 + 110 * 60, d.cihaz.yoklama().bitis());
}

// Erken bitirme (uzun ders): 30. dk'dan önce ret; sonra çıkış hemen açılır, 15 dk sonra oturum kapanır
void test_erken_bitirme() {
    Duzenek d;
    const std::string bitir = R"({"komut":"ders_erken_bitir"})";
    TEST_ASSERT_TRUE(d.komut(bitir).find("Açık ders yok") != std::string::npos);
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00","sure_dk":120})");
    d.okut(1001);
    d.okut(1002);
    d.saateGit(T13 + 30 * 60 - 1);
    TEST_ASSERT_TRUE(d.komut(bitir).find("en erken 13:30") != std::string::npos);
    d.saateGit(T13 + 60 * 60);
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("ZATEN_VAR", d.sonDurum().c_str());      // planlanan çıkış 14:45
    int64_t an = d.simdi;
    TEST_ASSERT_TRUE(d.komut(bitir).find("true") != std::string::npos);
    TEST_ASSERT_TRUE(d.komut(bitir).find("zaten bitti") != std::string::npos);
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("CIKIS_ALINDI", d.sonDurum().c_str());
    d.saateGit(an + 15 * 60 - 1);
    TEST_ASSERT_EQUAL(Mod::DERS, d.cihaz.mod());
    d.saateGit(an + 15 * 60 + 1);
    TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
    TEST_ASSERT_EQUAL_STRING("0", d.satir("/BLM4021/devamsizlik.csv", "99011001")[3].c_str());
    TEST_ASSERT_EQUAL_STRING("0.5", d.satir("/BLM4021/devamsizlik.csv", "99011002")[3].c_str());
}

// Elektrik kesintisi: erken bitiş ve alınmış çıkış korunur; çıkış ikinci kez alınmaz
void test_cikis_yeniden_baslatma() {
    Duzenek d;
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00","sure_dk":120})");
    d.okut(1001);
    d.okut(1002);
    d.saateGit(T13 + 55 * 60);
    d.komut(R"({"komut":"ders_erken_bitir"})");
    int64_t bitis = d.cihaz.yoklama().bitis();
    TEST_ASSERT_EQUAL_INT64(bitis + 15 * 60, d.cihaz.yoklama().kapanis());
    d.okut(1001);
    d.okut(1003);                                    // girişi yok → yalnız çıkış
    TEST_ASSERT_EQUAL_STRING("YALNIZ_CIKIS", d.sonDurum().c_str());
    SahteGeriBildirim gb2;
    Cihaz c2(d.sensor, gb2, d.depo);
    c2.baslat(0, d.simdi);
    c2.adim(10, d.simdi);
    TEST_ASSERT_EQUAL(Mod::DERS, c2.mod());
    TEST_ASSERT_EQUAL_INT64(bitis, c2.yoklama().bitis());
    TEST_ASSERT_EQUAL_INT64(bitis, c2.yoklama().cikisAcilis());
    TEST_ASSERT_EQUAL_INT64(bitis + 15 * 60, c2.yoklama().kapanis());   // 15 dk korunur (10'a düşmez)
    TEST_ASSERT_EQUAL(YoklamaDurumu::YALNIZ_CIKIS, c2.yoklama().tablo()[2].durum);
    YoklamaSatiri s;
    TEST_ASSERT_EQUAL(OkutmaKarari::ZATEN_CIKTI, c2.yoklama().okutma("99011001", d.simdi, s));
    TEST_ASSERT_EQUAL(OkutmaKarari::CIKIS_ALINDI, c2.yoklama().okutma("99011002", d.simdi, s));
    TEST_ASSERT_EQUAL(OkutmaKarari::ZATEN_CIKTI, c2.yoklama().okutma("99011003", d.simdi, s));
}

// Kullanıcının örneği: 50 dk'lık ders 30. dakikada bitirilir → çıkış 30:00–45:00 arası açık, sonra oturum kapanır
void test_erken_bitirme_30_45() {
    Duzenek d;
    DersYoklama& y = d.cihaz.yoklama();
    YoklamaSatiri s;
    const int64_t an = T13 + 30 * 60;
    y.baslat("BLM4021", T13, 50);
    for (const char* n : {"99011001", "99011002", "99011003"}) y.okutma(n, T13 + 60, s);
    TEST_ASSERT_EQUAL(ErkenBitirme::SURE_DOLMADI, y.erkenBitir(an - 1));              // 29:59
    TEST_ASSERT_EQUAL(OkutmaKarari::ZATEN_VAR, y.okutma("99011001", an, s));          // çıkış henüz kapalı
    TEST_ASSERT_EQUAL(ErkenBitirme::TAMAM, y.erkenBitir(an));                         // tam 30:00
    TEST_ASSERT_EQUAL(ErkenBitirme::ZATEN_BITTI, y.erkenBitir(an + 60));              // ikinci kez süreyi uzatamaz
    TEST_ASSERT_EQUAL_INT64(an, y.cikisAcilis());
    TEST_ASSERT_EQUAL_INT64(an + 15 * 60, y.kapanis());
    TEST_ASSERT_EQUAL(OkutmaKarari::CIKIS_ALINDI, y.okutma("99011001", an, s));
    TEST_ASSERT_EQUAL(OkutmaKarari::CIKIS_ALINDI, y.okutma("99011002", an + 15 * 60 - 1, s));   // 44:59
    TEST_ASSERT_EQUAL(OkutmaKarari::ZATEN_VAR, y.okutma("99011003", an + 15 * 60, s));          // 45:00 kapalı
    TEST_ASSERT_FALSE(y.suresiDoldu(an + 15 * 60 - 1));
    TEST_ASSERT_TRUE(y.suresiDoldu(an + 15 * 60));
}

// Planlanan çıkış penceresi açıkken (35. dk'dan sonra) erken bitirme: alınan çıkışlar kalır, yine 15 dk verilir
void test_erken_bitirme_pencere_acikken() {
    Duzenek d;
    DersYoklama& y = d.cihaz.yoklama();
    YoklamaSatiri s;
    for (int dk : {40, 49}) {
        y.baslat("BLM4021", T13, 50);
        for (const char* n : {"99011001", "99011002"}) y.okutma(n, T13 + 60, s);
        TEST_ASSERT_EQUAL(OkutmaKarari::CIKIS_ALINDI, y.okutma("99011001", T13 + 36 * 60, s));
        TEST_ASSERT_EQUAL(ErkenBitirme::TAMAM, y.erkenBitir(T13 + dk * 60));
        TEST_ASSERT_EQUAL_INT64(T13 + 35 * 60, y.cikisAcilis());
        TEST_ASSERT_EQUAL_INT64(T13 + (dk + 15) * 60, y.kapanis());
        TEST_ASSERT_EQUAL(OkutmaKarari::ZATEN_CIKTI, y.okutma("99011001", T13 + dk * 60 + 5, s));
        TEST_ASSERT_EQUAL(OkutmaKarari::CIKIS_ALINDI, y.okutma("99011002", T13 + (dk + 15) * 60 - 1, s));
    }
    y.baslat("BLM4021", T13, 50);   // normal bitişten sonra (50. dk) erken bitirme yok
    TEST_ASSERT_EQUAL(ErkenBitirme::ZATEN_BITTI, y.erkenBitir(T13 + 50 * 60));
    TEST_ASSERT_EQUAL_INT64(T13 + 60 * 60, y.kapanis());   // önceki dersin 15 dk'sı yeni derse taşınmaz
}

// Yalnız çıkış: girişi yokken çıkış penceresinde okutan 0,5 alır; pencere dışında kabul edilmez
void test_yalniz_cikis() {
    Duzenek d;
    d.komut(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    const std::string dosya = d.cihaz.yoklama().dosya();
    d.okut(1001);
    d.saateGit(T13 + 32 * 60);
    d.okut(1004);                                                     // giriş kapalı, çıkış 13:35'te
    TEST_ASSERT_EQUAL_STRING("KAPALI", d.sonDurum().c_str());
    TEST_ASSERT_EQUAL_STRING("Çıkış 13:35'de", d.cihaz.ekran().satir[2].c_str());
    TEST_ASSERT_EQUAL_STRING("GELMEDI", d.satir(dosya, "99011004")[3].c_str());
    d.saateGit(T13 + 36 * 60);
    d.okut(1004);
    TEST_ASSERT_EQUAL_STRING("YALNIZ_CIKIS", d.sonDurum().c_str());
    TEST_ASSERT_EQUAL(Renk::SARI, d.cihaz.ekran().renk);
    TEST_ASSERT_EQUAL_STRING("YALNIZ ÇIKIŞ (0,5)", d.cihaz.ekran().satir[2].c_str());
    d.okut(1004);
    TEST_ASSERT_EQUAL_STRING("ZATEN_CIKTI", d.sonDurum().c_str());    // ikinci okutma değiştirmez
    d.okut(1031);
    TEST_ASSERT_EQUAL_STRING("DERSTE_YOK", d.sonDurum().c_str());
    auto s = d.satir(dosya, "99011004");
    TEST_ASSERT_EQUAL_STRING("YALNIZ_CIKIS", s[3].c_str());
    TEST_ASSERT_EQUAL_STRING("", s[4].c_str());                       // giriş saati yok
    TEST_ASSERT_EQUAL_STRING("0.5", s[5].c_str());
    TEST_ASSERT_EQUAL_STRING("13:36", s[6].substr(0, 5).c_str());
    d.saateGit(T13 + 60 * 60 + 2);
    auto t = d.satir("/BLM4021/devamsizlik.csv", "99011004");         // toplam;oturum;geldi;gec;gelmedi;cikis_yok;yalniz_cikis
    const char* beklenen[] = {"0.5", "1", "0", "0", "0", "0", "1"};
    for (int i = 0; i < 7; i++) TEST_ASSERT_EQUAL_STRING(beklenen[i], t[3 + i].c_str());
    TEST_ASSERT_EQUAL_STRING("1", d.satir("/BLM4021/devamsizlik.csv", "99011002")[3].c_str());   // hiç okutmayan
}

// Yalnız çıkış sınırları: açılış saniyesi dahil, kapanış saniyesi hariç; erken bitirilen derste de aynı
void test_yalniz_cikis_sinirlari() {
    for (bool erken : {false, true}) {
        Duzenek d;
        DersYoklama& y = d.cihaz.yoklama();
        YoklamaSatiri s;
        y.baslat("BLM4021", T13, 50);
        if (erken) TEST_ASSERT_EQUAL(ErkenBitirme::TAMAM, y.erkenBitir(T13 + 30 * 60));
        const int64_t ac = T13 + (erken ? 30 : 35) * 60, kapan = T13 + (erken ? 45 : 60) * 60;
        // açılıştan 1 sn önce: normal derste giriş kapalı; erken bitirilende (29:59) hâlâ giriş süresi
        TEST_ASSERT_EQUAL(erken ? OkutmaKarari::GEC_GELDI : OkutmaKarari::KAPALI, y.okutma("99011001", ac - 1, s));
        TEST_ASSERT_EQUAL(OkutmaKarari::YALNIZ_CIKIS, y.okutma("99011002", ac, s));
        TEST_ASSERT_EQUAL(OkutmaKarari::YALNIZ_CIKIS, y.okutma("99011003", kapan - 1, s));
        TEST_ASSERT_EQUAL(OkutmaKarari::KAPALI, y.okutma("99011004", kapan, s));
        y.girisiKapat(kapan);   // giriş kapanışı yalnız çıkış okutanı GELMEDI yapmaz
        TEST_ASSERT_EQUAL_INT(2, y.sayi(YoklamaDurumu::YALNIZ_CIKIS));
    }
}

// V4 dosyaları: devamsizlik.csv'de yalniz_cikis sütunu, oturum.json'da kapanis yok → toplamlar korunur, çıkış +10 dk
void test_v4_dosya_uyumu() {
    Duzenek d(false);
    d.depo.yaz("/BLM4021/devamsizlik.csv",
               "numara;ad;soyad;toplam_devamsizlik;oturum;geldi;gec_geldi;gelmedi;cikis_yok\n"
               "99011001;Ahmet;Yılmaz;1.5;3;1;1;1;1\n");
    d.depo.yaz("/BLM4021/yoklama_20261204_1300.csv", "numara;ad;soyad;durum;saat;devamsizlik;cikis_saati\n"
                                                     "99011001;Ahmet;Yılmaz;GELMEDI;;1;\n");
    d.depo.yaz("/oturum.json", R"({"tur":"DERS","ders":"BLM4021","baslangic":1796389200,"bitis":1796394600})");   // 14:30
    d.simdi = T13 + 80 * 60;
    d.cihaz.baslat(d.ms, d.simdi);
    TEST_ASSERT_EQUAL_INT64(T13 + 75 * 60, d.cihaz.yoklama().cikisAcilis());
    TEST_ASSERT_EQUAL_INT64(T13 + 100 * 60, d.cihaz.yoklama().kapanis());
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("YALNIZ_CIKIS", d.sonDurum().c_str());
    d.komut(R"({"komut":"oturum_bitir"})");
    auto s = d.satir("/BLM4021/devamsizlik.csv", "99011001");
    const char* beklenen[] = {"2", "4", "1", "1", "1", "1", "1"};
    for (int i = 0; i < 7; i++) TEST_ASSERT_EQUAL_STRING(beklenen[i], s[3 + i].c_str());
}

// V3'ten kalan dosyalar (çıkış sütunları ve bitiş bilgisi yok) yeni sürümde okunur, toplamlar korunur
void test_eski_dosya_uyumu() {
    Duzenek d(false);
    d.depo.yaz("/BLM4021/devamsizlik.csv", "numara;ad;soyad;toplam_devamsizlik;oturum;geldi;gec_geldi;gelmedi\n"
                                           "99011001;Ahmet;Yılmaz;1.5;3;1;1;1\n");
    d.depo.yaz("/BLM4021/yoklama_20261204_1300.csv", "numara;ad;soyad;durum;saat;devamsizlik\n"
                                                     "99011001;Ahmet;Yılmaz;GELDI;13:02:00;0\n");
    d.depo.yaz("/oturum.json", R"({"tur":"DERS","ders":"BLM4021","baslangic":1796389200})");
    d.simdi = T13 + 40 * 60;
    d.cihaz.baslat(d.ms, d.simdi);
    TEST_ASSERT_EQUAL(Mod::DERS, d.cihaz.mod());
    TEST_ASSERT_EQUAL_INT64(T13 + 50 * 60, d.cihaz.yoklama().bitis());
    d.okut(1001);
    TEST_ASSERT_EQUAL_STRING("CIKIS_ALINDI", d.sonDurum().c_str());
    d.saateGit(T13 + 60 * 60 + 1);
    auto s = d.satir("/BLM4021/devamsizlik.csv", "99011001");
    TEST_ASSERT_EQUAL_STRING("1.5", s[3].c_str());
    TEST_ASSERT_EQUAL_STRING("4", s[4].c_str());
    TEST_ASSERT_EQUAL_STRING("0", s[8].c_str());
}

// Gece yarısını aşan derste yeniden başlatma: saatler doğru güne yerleşir
void test_gece_yarisi_yeniden_baslatma() {
    Duzenek d(false);
    const int64_t bas = T13 + 10 * 3600 + 30 * 60;   // 23:30
    YoklamaSatiri s;
    DersYoklama y(d.cihaz.veri(), d.depo);
    y.baslat("BLM4021", bas, 60);                    // bitiş 00:30
    y.okutma("99011001", bas + 60, s);
    y.okutma("99011001", bas + 50 * 60, s);          // çıkış 00:20 (ertesi gün)
    DersYoklama y2(d.cihaz.veri(), d.depo);
    y2.devamEt("BLM4021", bas, y.bitis());
    TEST_ASSERT_EQUAL_INT64(bas + 60, y2.tablo()[0].zaman);
    TEST_ASSERT_EQUAL_INT64(bas + 50 * 60, y2.tablo()[0].cikis);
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
    RUN_TEST(test_cikis_sinirlari);
    RUN_TEST(test_cikis_devamsizlik_tablosu);
    RUN_TEST(test_ders_suresi_siniri);
    RUN_TEST(test_erken_bitirme);
    RUN_TEST(test_erken_bitirme_30_45);
    RUN_TEST(test_erken_bitirme_pencere_acikken);
    RUN_TEST(test_yalniz_cikis);
    RUN_TEST(test_yalniz_cikis_sinirlari);
    RUN_TEST(test_v4_dosya_uyumu);
    RUN_TEST(test_cikis_yeniden_baslatma);
    RUN_TEST(test_eski_dosya_uyumu);
    RUN_TEST(test_gece_yarisi_yeniden_baslatma);
    return UNITY_END();
}
