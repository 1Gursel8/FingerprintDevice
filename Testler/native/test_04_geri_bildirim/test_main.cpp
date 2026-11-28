// test_04_geri_bildirim — Adım 4: LED/buzzer desenleri, ekran metni, tanıma geri bildirimi, butonlar, saat.
#include <unity.h>
#include "bellek_depo.h"
#include "cihaz.h"
#include "desen.h"
#include "sahte_geri_bildirim.h"
#include "sahte_sensor.h"
#include "tanima.h"

using namespace cekirdek;

void setUp() {}
void tearDown() {}

// Eşleşme: yeşil LED sabit yanar, kırmızı yok
void test_eslesme_yesil() {
    TanimaSonucu t;
    t.kod = TanimaKod::TANINDI;
    t.ogrenci = {3, "99011003", "Mehmet", "Kaya"};
    Mesaj m = tanimaMesaji(t, "13:05");
    TEST_ASSERT_EQUAL_STRING("Mehmet Kaya", m.satir[0].c_str());
    TEST_ASSERT_EQUAL_STRING("99011003", m.satir[1].c_str());
    for (uint32_t ms = 0; ms < m.sure_ms; ms += 50) {
        CikisDurumu c = desenDurumu(m, ms);
        TEST_ASSERT_EQUAL_UINT8(255, c.g);
        TEST_ASSERT_EQUAL_UINT8(0, c.r);
        TEST_ASSERT_FALSE(c.buzzer);   // buzzer yalnız hata durumunda öter (KARARLAR R3)
    }
}

// Eşleşme yok: kırmızı LED 250 ms aralıkla yanıp söner, buzzer 200/200 ms öter, yeşil hiç yanmaz
void test_eslesme_yok_kirmizi_alarm() {
    TanimaSonucu t;
    t.kod = TanimaKod::TANINMADI;
    Mesaj m = tanimaMesaji(t, "13:05");
    TEST_ASSERT_EQUAL_STRING("EŞLEŞME YOK", m.satir[0].c_str());
    TEST_ASSERT_EQUAL_UINT8(255, desenDurumu(m, 0).r);
    TEST_ASSERT_EQUAL_UINT8(0, desenDurumu(m, 300).r);     // sönük yarım periyot
    TEST_ASSERT_EQUAL_UINT8(255, desenDurumu(m, 520).r);
    TEST_ASSERT_TRUE(desenDurumu(m, 100).buzzer);
    TEST_ASSERT_FALSE(desenDurumu(m, 250).buzzer);
    TEST_ASSERT_TRUE(desenDurumu(m, 410).buzzer);
    TEST_ASSERT_FALSE(desenDurumu(m, m.sure_ms + 10).buzzer);   // mesaj süresi bitince susar
    int yanma = 0, otme = 0;
    for (uint32_t ms = 0; ms < m.sure_ms; ms++) {
        CikisDurumu c = desenDurumu(m, ms);
        TEST_ASSERT_EQUAL_UINT8(0, c.g);
        yanma += c.r > 0; otme += c.buzzer;
    }
    TEST_ASSERT_INT_WITHIN(100, (int)m.sure_ms / 2, yanma);  // ≈ %50 yanık (son periyot yarım kalabilir)
    TEST_ASSERT_INT_WITHIN(100, (int)m.sure_ms / 2, otme);   // ≈ %50 öter
}

// Kısa ve iki kısa bip zamanlaması
void test_bip_desenleri() {
    Mesaj m;
    m.bip = BipDesen::KISA;
    TEST_ASSERT_TRUE(desenDurumu(m, 0).buzzer);
    TEST_ASSERT_FALSE(desenDurumu(m, 100).buzzer);
    m.bip = BipDesen::IKI_KISA;
    TEST_ASSERT_TRUE(desenDurumu(m, 50).buzzer);
    TEST_ASSERT_FALSE(desenDurumu(m, 150).buzzer);
    TEST_ASSERT_TRUE(desenDurumu(m, 250).buzzer);
    TEST_ASSERT_FALSE(desenDurumu(m, 350).buzzer);
    m.bip = BipDesen::SESSIZ;
    for (uint32_t ms = 0; ms < 3000; ms += 10) TEST_ASSERT_FALSE(desenDurumu(m, ms).buzzer);
}

// UTF-8 kısaltma: harf ortasından bölmez
void test_kisalt() {
    TEST_ASSERT_EQUAL_INT(12, (int)harfSayisi("Çağrı Şimşek"));
    TEST_ASSERT_EQUAL_STRING("Çağrı Şimşek", kisalt("Çağrı Şimşek", 21).c_str());
    TEST_ASSERT_EQUAL_STRING("Çağrı Ş.", kisalt("Çağrı Şimşek", 8).c_str());
    TEST_ASSERT_EQUAL_STRING("Gülşah Doğanoğlu Yıl.", kisalt("Gülşah Doğanoğlu Yılmazer", 21).c_str());
    TEST_ASSERT_EQUAL_INT(21, (int)harfSayisi(kisalt("Gülşah Doğanoğlu Yılmazer", 21)));
}

// Mesaj süresi bitince cihaz bekleme ekranına döner (LED sönük mavi, buzzer sessiz)
void test_mesaj_sonra_bekleme() {
    SahteSensor s; BellekDepo d; SahteGeriBildirim gb;
    Cihaz c(s, gb, d);
    uint32_t ms = 0;
    const int64_t T = 1796389200;
    c.baslat(ms, T);
    s.parmakKoy(77);   // kayıtsız parmak
    for (int i = 0; i < 40; i++) c.adim(ms += 10, T);
    s.parmakKaldir();
    TEST_ASSERT_EQUAL_STRING("EŞLEŞME YOK", c.ekran().satir[0].c_str());
    for (int i = 0; i < 300; i++) c.adim(ms += 10, T);   // 3 sn
    TEST_ASSERT_EQUAL_STRING("HAZIR", c.ekran().satir[0].c_str());
    CikisDurumu cd = desenDurumu(c.ekran(), 100);
    TEST_ASSERT_EQUAL_UINT8(30, cd.b);
    TEST_ASSERT_FALSE(cd.buzzer);
}

// BTN1 bilgi ekranı; BTN2 kayıtta öğrenci atlar
void test_butonlar() {
    SahteSensor s; BellekDepo d; SahteGeriBildirim gb;
    Cihaz c(s, gb, d);
    c.agBilgisi("Yoklama-D1", "192.168.4.1");
    c.baslat(0, 0);
    c.buton(1, 10, 0);
    TEST_ASSERT_EQUAL_STRING("Wi-Fi: Yoklama-D1", c.ekran().satir[0].c_str());
    c.komut(R"({"komut":"ders_ekle","kod":"D1","ad":"Ders","ogrenciler":[{"numara":"1","ad":"A","soyad":"B"},{"numara":"2","ad":"C","soyad":"D"}]})", 20, 0);
    c.komut(R"({"komut":"kayit_baslat","ders":"D1"})", 30, 0);
    c.buton(2, 40, 0);
    TEST_ASSERT_EQUAL_STRING("2", c.kayit().durum().ogrenci.numara.c_str());
}

// saat_ayarla komutu ayarlayıcıyı çağırır; hatalı biçim reddedilir
void test_saat_ayarla() {
    SahteSensor s; BellekDepo d; SahteGeriBildirim gb;
    Cihaz c(s, gb, d);
    int64_t ayarlanan = 0;
    c.saatAyarlayici([&](int64_t e) { ayarlanan = e; });
    std::string r = c.komut(R"({"komut":"saat_ayarla","zaman":"2026-12-04 13:00"})", 0, 0);
    TEST_ASSERT_TRUE(r.find("true") != std::string::npos);
    TEST_ASSERT_EQUAL_INT64(1796389200LL, ayarlanan);
    TEST_ASSERT_TRUE(c.komut(R"({"komut":"saat_ayarla","zaman":"dün"})", 0, 0).find("false") != std::string::npos);
}

// Saat geçersizse (RTC pilsiz, elektrik kesildi → 2000 yılı) bekleme ekranında uyarı; oturum başlatılamaz
void test_gecersiz_saat_uyarisi() {
    SahteSensor s; BellekDepo d; SahteGeriBildirim gb;
    Cihaz c(s, gb, d);
    const int64_t Y2000 = 946684800;
    c.baslat(0, Y2000);
    c.adim(10, Y2000);
    TEST_ASSERT_EQUAL_STRING("SAATİ EŞİTLEYİN", c.ekran().satir[3].c_str());
    TEST_ASSERT_EQUAL(Renk::SARI, c.ekran().renk);
    c.komut(R"({"komut":"ders_ekle","kod":"D1","ad":"D","ogrenciler":[{"numara":"1","ad":"A","soyad":"B"}]})", 20, Y2000);
    TEST_ASSERT_TRUE(c.komut(R"({"komut":"yoklama_baslat","ders":"D1","baslangic":"2026-12-04 13:00"})", 30, Y2000)
                         .find("saati eşitleyin") != std::string::npos);
    TEST_ASSERT_TRUE(c.komut(R"({"komut":"sinav_baslat","ders":"D1","satir":2,"sutun":2})", 30, Y2000)
                         .find("false") != std::string::npos);
    TEST_ASSERT_TRUE(Cihaz::saatGecerli(1796389200));
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_eslesme_yesil);
    RUN_TEST(test_eslesme_yok_kirmizi_alarm);
    RUN_TEST(test_bip_desenleri);
    RUN_TEST(test_kisalt);
    RUN_TEST(test_mesaj_sonra_bekleme);
    RUN_TEST(test_butonlar);
    RUN_TEST(test_saat_ayarla);
    RUN_TEST(test_gecersiz_saat_uyarisi);
    return UNITY_END();
}
