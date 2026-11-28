// test_02_kayit — Adım 2: Kayıt Modu (sıralı kayıt, ders adına göre dosyalar, ortak şablon).
#include <unity.h>
#include <string>
#include "bellek_depo.h"
#include "cihaz.h"
#include "csv.h"
#include "sahte_geri_bildirim.h"
#include "sahte_sensor.h"

using namespace cekirdek;

void setUp() {}
void tearDown() {}

// Test düzeneği: sahte sensör + RAM deposu + kayıt eden geri bildirim + cihaz; sanal saat
struct Duzenek {
    SahteSensor sensor{162, 9};
    BellekDepo depo;
    SahteGeriBildirim gb;
    Cihaz cihaz{sensor, gb, depo};
    uint32_t ms = 0;
    int64_t simdi = 1796389200;   // 2026-12-04 13:00
    Duzenek() { cihaz.baslat(ms, simdi); }
    void bekle(uint32_t sure) { for (uint32_t t = 0; t < sure; t += 10) { ms += 10; cihaz.adim(ms, simdi); } }
    // Parmağı koy, 500 ms tut, kaldır, 300 ms bekle
    void okut(int parmak) { sensor.parmakKoy(parmak); bekle(500); sensor.parmakKaldir(); bekle(300); }
    // Bir öğrenciyi kaydet: aynı parmak iki kez
    void kaydet(int parmak) { okut(parmak); okut(parmak); }
    std::string komut(const std::string& j) { return cihaz.komut(j, ms, simdi); }
    std::string dosya(const std::string& yol) { std::string s; depo.oku(yol, s); return s; }
};

static const char* DERS_BLM4021 =
    R"({"komut":"ders_ekle","kod":"BLM4021","ad":"Gömülü Sistemler","ogrenciler":[
      {"numara":"99011001","ad":"Ahmet","soyad":"Yılmaz"},{"numara":"99011002","ad":"Ayşe","soyad":"Demir"},
      {"numara":"99011003","ad":"Mehmet","soyad":"Kaya"},{"numara":"99011004","ad":"Zeynep","soyad":"Şahin"},
      {"numara":"99011005","ad":"Mustafa","soyad":"Çelik"}]})";

// Ders eklenince dosyalar ders koduyla oluşur, başlıklar doğru, şablonlar 0
void test_ders_dosyalari() {
    Duzenek d;
    TEST_ASSERT_TRUE(d.komut(DERS_BLM4021).find("\"ok\":true") != std::string::npos);
    TEST_ASSERT_EQUAL_STRING("kod;ad\nBLM4021;Gömülü Sistemler\n", d.dosya("/dersler.csv").c_str());
    auto s = csvCoz(d.dosya("/BLM4021/ogrenciler.csv"));
    TEST_ASSERT_EQUAL_INT(6, (int)s.size());
    TEST_ASSERT_EQUAL_STRING("sablon_id;numara;ad;soyad", alanlariBirlestir(s[0]).c_str());
    TEST_ASSERT_EQUAL_STRING("0;99011004;Zeynep;Şahin", alanlariBirlestir(s[4]).c_str());
}

// Ders kodu verilmezse ders adından üretilir (Türkçe harfler ASCII'ye)
void test_ders_kodu_addan() {
    TEST_ASSERT_EQUAL_STRING("GOMULUSISTEMLER", dersKoduYap("Gömülü Sistemler").c_str());
    TEST_ASSERT_EQUAL_STRING("BLM4021", dersKoduYap("blm 4021").c_str());
    // en çok 16 karakter (LittleFS dosya adı sınırına pay bırakır)
    TEST_ASSERT_EQUAL_STRING("ISLETIMSISTEMLER", dersKoduYap("İşletim Sistemleri").c_str());
}

// 5 öğrenci sırayla kaydedilir: şablonlar 1..5, sensörde doğru parmaklar, dosyalar tutarlı
void test_sirali_kayit() {
    Duzenek d;
    d.komut(DERS_BLM4021);
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})").find("true") != std::string::npos);
    TEST_ASSERT_EQUAL(Mod::KAYIT, d.cihaz.mod());
    for (int i = 1; i <= 5; i++) {
        TEST_ASSERT_EQUAL_INT(i - 1, d.cihaz.kayit().durum().sira);
        d.kaydet(100 + i);
    }
    TEST_ASSERT_EQUAL(KayitAdim::BITTI, d.cihaz.kayit().durum().adim);
    TEST_ASSERT_EQUAL_INT(5, d.cihaz.kayit().durum().kaydedilen);
    auto ogr = d.cihaz.veri().ogrenciler("BLM4021");
    for (int i = 0; i < 5; i++) {
        TEST_ASSERT_EQUAL_INT(i + 1, ogr[i].sablon_id);
        TEST_ASSERT_EQUAL_INT(101 + i, d.sensor.sablonlar().at(i + 1));   // şablon i+1 → parmak 101+i
    }
    TEST_ASSERT_EQUAL_INT(5, (int)d.cihaz.veri().sablonlar().size());
    TEST_ASSERT_EQUAL_STRING("KAYIT TAMAMLANDI", d.gb.son().satir[0].c_str());
}

// İkinci okutmada farklı parmak: şablon kaydedilmez, aynı öğrenci baştan
void test_uyusmayan_okutma() {
    Duzenek d;
    d.komut(DERS_BLM4021);
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    d.okut(101);
    d.okut(999);   // başka parmak
    TEST_ASSERT_EQUAL(KayitAdim::OKUT1, d.cihaz.kayit().durum().adim);
    TEST_ASSERT_EQUAL_INT(0, d.sensor.sablonSayisi());
    TEST_ASSERT_EQUAL_STRING("99011001", d.cihaz.kayit().durum().ogrenci.numara.c_str());
    d.kaydet(101);
    TEST_ASSERT_EQUAL_INT(1, d.sensor.sablonSayisi());
    TEST_ASSERT_EQUAL_STRING("99011002", d.cihaz.kayit().durum().ogrenci.numara.c_str());
}

// Başka öğrenciye kayıtlı parmak reddedilir
void test_ayni_parmak_iki_ogrenci() {
    Duzenek d;
    d.komut(DERS_BLM4021);
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    d.kaydet(101);          // Ahmet
    d.okut(101);            // Ayşe aynı parmağı deniyor
    TEST_ASSERT_EQUAL(KayitAdim::OKUT1, d.cihaz.kayit().durum().adim);
    bool reddedildi = false;
    for (auto& k : d.gb.gecmis) if (k.m.satir[2] == "99011001") reddedildi = true;
    TEST_ASSERT_TRUE(reddedildi);
    TEST_ASSERT_EQUAL_INT(1, d.sensor.sablonSayisi());
}

// Atlanan öğrencinin şablonu 0 kalır, sıradaki devam eder; sonra yeniden başlatınca atlanana dönülür
void test_atla_ve_devam() {
    Duzenek d;
    d.komut(DERS_BLM4021);
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    d.kaydet(101);
    d.komut(R"({"komut":"kayit_atla"})");     // Ayşe yok
    d.kaydet(103);
    d.komut(R"({"komut":"kayit_bitir"})");
    TEST_ASSERT_EQUAL(Mod::BEKLEME, d.cihaz.mod());
    auto ogr = d.cihaz.veri().ogrenciler("BLM4021");
    TEST_ASSERT_EQUAL_INT(1, ogr[0].sablon_id);
    TEST_ASSERT_EQUAL_INT(0, ogr[1].sablon_id);
    TEST_ASSERT_EQUAL_INT(2, ogr[2].sablon_id);
    // yeniden başlat: ilk kayıtsız öğrenci (Ayşe) sırada
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    TEST_ASSERT_EQUAL_STRING("99011002", d.cihaz.kayit().durum().ogrenci.numara.c_str());
}

// İkinci ders: ortak öğrenciler okutma yapmadan aynı şablonu alır, yalnız yeniler okutur
void test_ikinci_ders_ortak_sablon() {
    Duzenek d;
    d.komut(DERS_BLM4021);
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    for (int i = 1; i <= 5; i++) d.kaydet(100 + i);
    d.komut(R"({"komut":"kayit_bitir"})");
    d.komut(R"({"komut":"ders_ekle","kod":"BLM3011","ad":"Mikroişlemciler","ogrenciler":[
      {"numara":"99011004","ad":"Zeynep","soyad":"Şahin"},{"numara":"99011006","ad":"Elif","soyad":"Yıldız"},
      {"numara":"99011002","ad":"Ayşe","soyad":"Demir"}]})");
    // ders eklenirken ortak öğrenciler (Zeynep, Ayşe) kendi şablonlarıyla hemen eşlenir
    auto ilk = d.cihaz.veri().ogrenciler("BLM3011");
    TEST_ASSERT_EQUAL_INT(4, ilk[0].sablon_id);
    TEST_ASSERT_EQUAL_INT(0, ilk[1].sablon_id);
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM3011"})");
    // sırada yalnız Elif
    TEST_ASSERT_EQUAL_STRING("99011006", d.cihaz.kayit().durum().ogrenci.numara.c_str());
    d.kaydet(106);
    TEST_ASSERT_EQUAL(KayitAdim::BITTI, d.cihaz.kayit().durum().adim);
    TEST_ASSERT_EQUAL_INT(0, d.cihaz.kayit().durum().yeniden);
    TEST_ASSERT_EQUAL_INT(1, d.cihaz.kayit().durum().kaydedilen);
    auto ogr = d.cihaz.veri().ogrenciler("BLM3011");
    TEST_ASSERT_EQUAL_INT(4, ogr[0].sablon_id);
    TEST_ASSERT_EQUAL_INT(6, ogr[1].sablon_id);
    TEST_ASSERT_EQUAL_INT(2, ogr[2].sablon_id);
    TEST_ASSERT_EQUAL_INT(6, d.sensor.sablonSayisi());
    TEST_ASSERT_EQUAL_STRING("kod;ad\nBLM4021;Gömülü Sistemler\nBLM3011;Mikroişlemciler\n",
                             d.dosya("/dersler.csv").c_str());
}

// Kayıt modu açıkken başka mod başlatılamaz; olmayan ders reddedilir
void test_mod_kurallari() {
    Duzenek d;
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"kayit_baslat","ders":"YOK"})").find("false") != std::string::npos);
    d.komut(DERS_BLM4021);
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})").find("false") != std::string::npos);
}

// Olay günlüğü: her kayıt bir KAYDEDILDI olayı üretir
void test_olaylar() {
    Duzenek d;
    d.komut(DERS_BLM4021);
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    d.kaydet(101);
    d.kaydet(102);
    int kaydedildi = 0;
    for (auto& o : d.cihaz.olaylar()) if (o.durum == "KAYDEDILDI") kaydedildi++;
    TEST_ASSERT_EQUAL_INT(2, kaydedildi);
}

// Sensör kapasitesi dolarsa kayıt durur
void test_kapasite_dolu() {
    SahteSensor s(2, 1);
    BellekDepo depo;
    SahteGeriBildirim gb;
    Cihaz c(s, gb, depo);
    uint32_t ms = 0;
    c.baslat(ms, 0);
    c.komut(DERS_BLM4021, ms, 0);
    c.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})", ms, 0);
    auto okut = [&](int p) { s.parmakKoy(p); for (int i = 0; i < 50; i++) c.adim(ms += 10, 0);
                             s.parmakKaldir(); for (int i = 0; i < 30; i++) c.adim(ms += 10, 0); };
    for (int i = 1; i <= 3; i++) { okut(100 + i); okut(100 + i); }
    TEST_ASSERT_EQUAL(KayitAdim::BITTI, c.kayit().durum().adim);
    TEST_ASSERT_EQUAL_INT(2, c.kayit().durum().kaydedilen);
}

// Sensörde sahibi olmayan şablon (dosyalar silinmiş) kaydı engellemez; aynı numaranın üzerine yazılır
void test_sahipsiz_sablon_uzerine_yazilir() {
    Duzenek d;
    d.komut(DERS_BLM4021);
    // sensörde 7 numarada parmak 101 var ama tabloda sahibi yok
    d.sensor.parmakKoy(101); d.sensor.goruntuAl(); d.sensor.ozellikCikar(1); d.sensor.goruntuAl();
    d.sensor.ozellikCikar(2); d.sensor.modelOlustur(); d.sensor.modelKaydet(7); d.sensor.parmakKaldir();
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    d.kaydet(101);
    TEST_ASSERT_EQUAL_INT(1, d.cihaz.kayit().durum().kaydedilen);
    TEST_ASSERT_EQUAL_INT(7, d.cihaz.veri().numaraninSablonu("99011001"));
    TEST_ASSERT_EQUAL_INT(1, d.sensor.sablonSayisi());   // çift şablon oluşmadı
}

// Aynı numara farklı isimle gelirse uyarı döner
void test_isim_uyarisi() {
    Duzenek d;
    d.komut(DERS_BLM4021);
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    d.kaydet(101);
    d.komut(R"({"komut":"kayit_bitir"})");
    std::string r = d.komut(R"({"komut":"ders_ekle","kod":"BLM3011","ad":"M","ogrenciler":[{"numara":"99011001","ad":"Ahmet","soyad":"Yilmaz"}]})");
    TEST_ASSERT_TRUE(r.find("uyarilar") != std::string::npos);
    TEST_ASSERT_TRUE(r.find("Ahmet Yılmaz") != std::string::npos);
    std::string r2 = d.komut(R"({"komut":"ders_ekle","kod":"BLM3011","ad":"M","ogrenciler":[{"numara":"99011001","ad":"Ahmet","soyad":"Yılmaz"}]})");
    // isim artık parmak kaydıyla aynı: yalnız "dersteki isim güncellendi" bilgisi kalır, parmak uyarısı yok
    TEST_ASSERT_TRUE(r2.find("güncellendi") != std::string::npos);
    TEST_ASSERT_TRUE(r2.find("parmak '") == std::string::npos);
}

// Öğrenci silme: başka dersi yoksa şablonu sensörden de silinir; varsa korunur. Ders silme ve sensör temizleme
void test_silme_ve_temizleme() {
    Duzenek d;
    d.komut(DERS_BLM4021);
    d.komut(R"({"komut":"kayit_baslat","ders":"BLM4021"})");
    for (int i = 1; i <= 5; i++) d.kaydet(100 + i);
    d.komut(R"({"komut":"kayit_bitir"})");
    d.komut(R"({"komut":"ders_ekle","kod":"BLM3011","ad":"M","ogrenciler":[{"numara":"99011002","ad":"Ayşe","soyad":"Demir"}]})");
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"ogrenci_sil","ders":"BLM4021","numara":"99011001"})").find("true") != std::string::npos);
    TEST_ASSERT_EQUAL_INT(4, d.sensor.sablonSayisi());               // Ahmet'in şablonu silindi
    TEST_ASSERT_EQUAL_INT(0, d.cihaz.veri().numaraninSablonu("99011001"));
    d.komut(R"({"komut":"ogrenci_sil","ders":"BLM4021","numara":"99011002"})");
    TEST_ASSERT_EQUAL_INT(4, d.sensor.sablonSayisi());               // Ayşe başka derste: korunur
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"ogrenci_sil","ders":"BLM4021","numara":"1"})").find("false") != std::string::npos);
    d.komut(R"({"komut":"ders_sil","ders":"BLM4021"})");
    TEST_ASSERT_EQUAL_INT(1, d.sensor.sablonSayisi());               // yalnız Ayşe kaldı
    TEST_ASSERT_EQUAL_INT(1, (int)d.cihaz.veri().dersler().size());
    TEST_ASSERT_FALSE(d.depo.var("/BLM4021/ogrenciler.csv"));
    TEST_ASSERT_TRUE(d.komut(R"({"komut":"sensor_temizle"})").find("false") != std::string::npos);   // onaysız
    d.komut(R"({"komut":"sensor_temizle","onay":"EVET"})");
    TEST_ASSERT_EQUAL_INT(0, d.sensor.sablonSayisi());
    TEST_ASSERT_EQUAL_INT(0, (int)d.cihaz.veri().sablonlar().size());
    TEST_ASSERT_EQUAL_INT(0, d.cihaz.veri().ogrenciler("BLM3011")[0].sablon_id);
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_ders_dosyalari);
    RUN_TEST(test_ders_kodu_addan);
    RUN_TEST(test_sirali_kayit);
    RUN_TEST(test_uyusmayan_okutma);
    RUN_TEST(test_ayni_parmak_iki_ogrenci);
    RUN_TEST(test_atla_ve_devam);
    RUN_TEST(test_ikinci_ders_ortak_sablon);
    RUN_TEST(test_mod_kurallari);
    RUN_TEST(test_olaylar);
    RUN_TEST(test_kapasite_dolu);
    RUN_TEST(test_sahipsiz_sablon_uzerine_yazilir);
    RUN_TEST(test_isim_uyarisi);
    RUN_TEST(test_silme_ve_temizleme);
    return UNITY_END();
}
