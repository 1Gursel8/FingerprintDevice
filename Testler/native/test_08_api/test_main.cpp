// test_08_api — Adım 7: HTTP JSON API (uçlar, alanlar, olay sayfalama, komut, hatalar).
#include <unity.h>
#include <ArduinoJson.h>
#include <string>
#include "api.h"
#include "bellek_depo.h"
#include "sahte_geri_bildirim.h"
#include "sahte_sensor.h"

using namespace cekirdek;

void setUp() {}
void tearDown() {}

static const int64_t T = 1796389200;   // 2026-12-04 13:00

struct Duzenek {
    SahteSensor sensor{162, 6};
    BellekDepo depo;
    SahteGeriBildirim gb;
    Cihaz cihaz{sensor, gb, depo};
    uint32_t ms = 0;
    int64_t simdi = T;
    Duzenek() {
        cihaz.baslat(ms, simdi);
        post(R"({"komut":"ders_ekle","kod":"BLM4021","ad":"Gömülü Sistemler","ogrenciler":[
          {"numara":"99011001","ad":"Ahmet","soyad":"Yılmaz"},{"numara":"99011002","ad":"Ayşe","soyad":"Demir"}]})");
        for (int i = 1; i <= 2; i++) {
            sensor.parmakKoy(1000 + i); sensor.goruntuAl(); sensor.ozellikCikar(1); sensor.goruntuAl();
            sensor.ozellikCikar(2); sensor.modelOlustur(); sensor.modelKaydet(i); sensor.parmakKaldir();
            cihaz.veri().sablonEkle({i, "9901100" + std::to_string(i), "A", "B"});
        }
    }
    ApiYanit get(const std::string& yol, std::map<std::string, std::string> s = {}) {
        return apiIsle(cihaz, "GET", yol, s, "", ms, simdi);
    }
    ApiYanit post(const std::string& j) { return apiIsle(cihaz, "POST", "/api/komut", {}, j, ms, simdi); }
    void okut(int p) {
        sensor.parmakKoy(p);
        for (int i = 0; i < 10; i++) cihaz.adim(ms += 100, simdi);
        sensor.parmakKaldir();
        for (int i = 0; i < 10; i++) cihaz.adim(ms += 100, simdi);
    }
};

static JsonDocument coz(const ApiYanit& y) {
    JsonDocument d;
    TEST_ASSERT_FALSE(deserializeJson(d, y.govde));
    return d;
}

void test_durum() {
    Duzenek d;
    ApiYanit y = d.get("/api/durum");
    TEST_ASSERT_EQUAL_INT(200, y.kod);
    JsonDocument j = coz(y);
    TEST_ASSERT_EQUAL_STRING("BEKLEME", j["mod"]);
    TEST_ASSERT_EQUAL_STRING("2026-12-04 13:00:00", j["saat"]);
    TEST_ASSERT_TRUE(j["sensor"].as<bool>());
    TEST_ASSERT_EQUAL_INT(2, j["sablon"].as<int>());
    TEST_ASSERT_EQUAL_STRING("HAZIR", j["ekran"]["satirlar"][0]);
    TEST_ASSERT_TRUE(j["oturum"].isNull());
    TEST_ASSERT_TRUE(j["saat_gecerli"].as<bool>());
    TEST_ASSERT_TRUE(j["acilis"].is<uint32_t>());
}

// Başka dersteki kaydıyla tanınan öğrenci "kayıtlı (ortak)" görünür
void test_ortak_kayit_gorunumu() {
    Duzenek d;
    d.post(R"({"komut":"ders_ekle","kod":"BLM3011","ad":"M","ogrenciler":[{"numara":"99011002","ad":"A","soyad":"B"},{"numara":"99011099","ad":"C","soyad":"D"}]})");
    // BLM4021 dosyasında şablon 0 ama genel tabloda var → ortak
    JsonDocument o = coz(d.get("/api/ogrenciler", {{"ders", "BLM4021"}}));
    TEST_ASSERT_TRUE(o[0]["kayitli"].as<bool>());
    TEST_ASSERT_TRUE(o[0]["ortak"].as<bool>());
    JsonDocument o2 = coz(d.get("/api/ogrenciler", {{"ders", "BLM3011"}}));
    TEST_ASSERT_EQUAL_INT(2, o2[0]["sablon_id"].as<int>());   // ders eklenirken eşlendi
    TEST_ASSERT_FALSE(o2[1]["kayitli"].as<bool>());
    JsonDocument ders = coz(d.get("/api/dersler"));
    TEST_ASSERT_EQUAL_INT(2, ders[0]["kayitli"].as<int>());
    TEST_ASSERT_EQUAL_INT(1, ders[1]["kayitli"].as<int>());
}

void test_dersler_ogrenciler() {
    Duzenek d;
    JsonDocument j = coz(d.get("/api/dersler"));
    TEST_ASSERT_EQUAL_STRING("BLM4021", j[0]["kod"]);
    TEST_ASSERT_EQUAL_INT(2, j[0]["ogrenci"].as<int>());
    JsonDocument o = coz(d.get("/api/ogrenciler", {{"ders", "BLM4021"}}));
    TEST_ASSERT_EQUAL_INT(2, (int)o.size());
    TEST_ASSERT_EQUAL_STRING("Ayşe", o[1]["ad"]);
    TEST_ASSERT_EQUAL_INT(404, d.get("/api/ogrenciler", {{"ders", "YOK"}}).kod);
}

// Ders yoklaması: komut → durum.oturum → okutma → olaylar (sayfalama) → tablo
void test_yoklama_akisi() {
    Duzenek d;
    ApiYanit k = d.post(R"({"komut":"yoklama_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00"})");
    TEST_ASSERT_EQUAL_INT(200, k.kod);
    d.okut(1001);
    JsonDocument s = coz(d.get("/api/durum"));
    TEST_ASSERT_EQUAL_STRING("DERS", s["mod"]);
    TEST_ASSERT_EQUAL_INT(1, s["oturum"]["geldi"].as<int>());
    TEST_ASSERT_EQUAL_INT(2, s["oturum"]["toplam"].as<int>());
    long son = s["son_olay"];
    JsonDocument hepsi = coz(d.get("/api/olaylar", {{"sonra", "0"}}));
    TEST_ASSERT_EQUAL_INT(son, hepsi[hepsi.size() - 1]["no"].as<long>());
    JsonDocument yeni = coz(d.get("/api/olaylar", {{"sonra", std::to_string(son - 1)}}));
    TEST_ASSERT_EQUAL_INT(1, (int)yeni.size());
    TEST_ASSERT_EQUAL_STRING("GELDI", yeni[0]["durum"]);
    TEST_ASSERT_EQUAL_STRING("99011001", yeni[0]["numara"]);
    TEST_ASSERT_EQUAL_INT(0, (int)coz(d.get("/api/olaylar", {{"sonra", std::to_string(son)}})).size());
    JsonDocument t = coz(d.get("/api/tablo"));
    TEST_ASSERT_EQUAL_STRING("DERS", t["tur"]);
    TEST_ASSERT_EQUAL_STRING("GELDI", t["satirlar"][0]["durum"]);
    TEST_ASSERT_EQUAL_STRING("BEKLENIYOR", t["satirlar"][1]["durum"]);
    TEST_ASSERT_EQUAL_STRING("/BLM4021/yoklama_20261204_1300.csv", t["dosya"]);
}

// Sınav: tablo koltuk + salon; oturum kapandıktan sonra da son tablo okunur
void test_sinav_tablo() {
    Duzenek d;
    d.post(R"({"komut":"sinav_baslat","ders":"BLM4021","baslangic":"2026-12-04 13:00","satir":2,"sutun":3})");
    d.okut(1002);
    JsonDocument t = coz(d.get("/api/tablo"));
    TEST_ASSERT_EQUAL_STRING("SINAV", t["tur"]);
    TEST_ASSERT_EQUAL_INT(3, t["sutun"].as<int>());
    TEST_ASSERT_EQUAL_STRING("GIRDI", t["satirlar"][1]["durum"]);
    TEST_ASSERT_TRUE(std::string(t["satirlar"][1]["koltuk"].as<const char*>()).size() >= 2);
    d.post(R"({"komut":"oturum_bitir"})");
    JsonDocument t2 = coz(d.get("/api/tablo"));
    TEST_ASSERT_FALSE(t2["acik"].as<bool>());
    TEST_ASSERT_EQUAL_STRING("GELMEDI", t2["satirlar"][0]["durum"]);
}

// Dosya uçları: liste, içerik (CSV), yol güvenliği
void test_dosyalar() {
    Duzenek d;
    JsonDocument l = coz(d.get("/api/dosyalar", {{"ders", "BLM4021"}}));
    TEST_ASSERT_EQUAL_STRING("ogrenciler.csv", l[0]);
    ApiYanit f = d.get("/api/dosya", {{"yol", "/BLM4021/ogrenciler.csv"}});
    TEST_ASSERT_EQUAL_INT(200, f.kod);
    TEST_ASSERT_TRUE(f.tur.find("text/csv") == 0);
    TEST_ASSERT_TRUE(f.govde.find("99011002;Ayşe;Demir") != std::string::npos);
    TEST_ASSERT_EQUAL_INT(400, d.get("/api/dosya", {{"yol", "/../gizli"}}).kod);
    TEST_ASSERT_EQUAL_INT(404, d.get("/api/dosya", {{"yol", "/yok.csv"}}).kod);
}

void test_hatalar() {
    Duzenek d;
    TEST_ASSERT_EQUAL_INT(404, d.get("/api/bilinmeyen").kod);
    TEST_ASSERT_EQUAL_INT(404, apiIsle(d.cihaz, "DELETE", "/api/durum", {}, "", 0, T).kod);
    ApiYanit k = d.post("{bozuk json");
    TEST_ASSERT_EQUAL_INT(400, k.kod);
    TEST_ASSERT_FALSE(coz(k)["ok"].as<bool>());
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_durum);
    RUN_TEST(test_dersler_ogrenciler);
    RUN_TEST(test_yoklama_akisi);
    RUN_TEST(test_sinav_tablo);
    RUN_TEST(test_dosyalar);
    RUN_TEST(test_hatalar);
    RUN_TEST(test_ortak_kayit_gorunumu);
    return UNITY_END();
}
