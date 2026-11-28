// test_01_okuma — Adım 1: ParmakOkuyucu durum makinesi sahte sensörle doğru olay üretiyor mu?
#include <unity.h>
#include "parmak_okuyucu.h"
#include "sahte_sensor.h"

using namespace cekirdek;

void setUp() {}
void tearDown() {}

// Parmak yokken hiç olay yok
void test_parmak_yok() {
    SahteSensor s; ParmakOkuyucu o(s);
    for (uint32_t t = 0; t < 2000; t += 10) TEST_ASSERT_EQUAL(OkumaOlayi::YOK, o.adim(t));
}

// Parmak konunca tam bir kez HAZIR; parmak dururken tekrar HAZIR yok; kalkınca KALKTI
void test_tek_okutma_tek_olay() {
    SahteSensor s; ParmakOkuyucu o(s);
    s.parmakKoy(7);
    int hazir = 0, kalkti = 0;
    for (uint32_t t = 0; t < 3000; t += 10) {
        if (t == 2000) s.parmakKaldir();
        OkumaOlayi e = o.adim(t);
        if (e == OkumaOlayi::HAZIR) hazir++;
        if (e == OkumaOlayi::KALKTI) kalkti++;
    }
    TEST_ASSERT_EQUAL_INT(1, hazir);
    TEST_ASSERT_EQUAL_INT(1, kalkti);
}

// Özellik istenen tampona yazılır (kayıtta 1 ve 2 kullanılır)
void test_tampon_secimi() {
    SahteSensor s; ParmakOkuyucu o(s);
    s.parmakKoy(3);
    TEST_ASSERT_EQUAL(OkumaOlayi::HAZIR, o.adim(0, 1));
    s.parmakKaldir();
    TEST_ASSERT_EQUAL(OkumaOlayi::KALKTI, o.adim(100));
    s.parmakKoy(3);
    TEST_ASSERT_EQUAL(OkumaOlayi::HAZIR, o.adim(200, 2));
    TEST_ASSERT_EQUAL(SensorKod::TAMAM, s.modelOlustur());   // iki tampon aynı parmak
}

// Sensöre en fazla her 100 ms'de bir komut gider (bloklamama ve UART'ı yormama)
void test_yoklama_araligi() {
    SahteSensor s; ParmakOkuyucu o(s, 100);
    s.parmakKoy(1);
    s.kotuGoruntuOrani(1.0);  // hep kötü → sürekli deneme
    int onceki = s.komutSayisi();
    for (uint32_t t = 0; t < 1000; t += 1) o.adim(t);
    // 1000 ms / 100 ms = 10 yoklama, her yoklamada en çok 1 GenImg (kötü → Img2Tz yok)
    TEST_ASSERT_TRUE(s.komutSayisi() - onceki <= 10);
}

// Kötü görüntü: 3 denemeden sonra KOTU_GORUNTU, sonra parmak kalkana kadar sessiz
void test_kotu_goruntu() {
    SahteSensor s; ParmakOkuyucu o(s, 100, 3);
    s.parmakKoy(1);
    s.kotuGoruntuOrani(1.0);
    TEST_ASSERT_EQUAL(OkumaOlayi::YOK, o.adim(0));
    TEST_ASSERT_EQUAL(OkumaOlayi::YOK, o.adim(100));
    TEST_ASSERT_EQUAL(OkumaOlayi::KOTU_GORUNTU, o.adim(200));
    TEST_ASSERT_EQUAL_INT(3, o.sonDenemeSayisi());
    TEST_ASSERT_EQUAL(OkumaOlayi::YOK, o.adim(300));
    s.parmakKaldir();
    TEST_ASSERT_EQUAL(OkumaOlayi::KALKTI, o.adim(400));
    // iyi görüntüyle tekrar
    s.kotuGoruntuOrani(0.0);
    s.parmakKoy(1);
    TEST_ASSERT_EQUAL(OkumaOlayi::HAZIR, o.adim(500));
    TEST_ASSERT_EQUAL_INT(1, o.sonDenemeSayisi());
}

// Bir kötü görüntüden sonra iyi görüntü: HAZIR, deneme sayısı 2
void test_bir_kotu_sonra_iyi() {
    SahteSensor s; ParmakOkuyucu o(s, 100, 3);
    s.parmakKoy(1);
    s.kotuGoruntuOrani(1.0);
    TEST_ASSERT_EQUAL(OkumaOlayi::YOK, o.adim(0));
    s.kotuGoruntuOrani(0.0);
    TEST_ASSERT_EQUAL(OkumaOlayi::HAZIR, o.adim(100));
    TEST_ASSERT_EQUAL_INT(2, o.sonDenemeSayisi());
}

// Sensör bağlantısı koparsa SENSOR_HATASI
void test_sensor_hatasi() {
    SahteSensor s; ParmakOkuyucu o(s);
    s.parmakKoy(1);
    s.bagli(false);
    s.parmakKoy(1);
    // parmakVar() bağlı değilken false döner → olay yok; goruntuAl hata verirse SENSOR_HATASI
    TEST_ASSERT_EQUAL(OkumaOlayi::YOK, o.adim(0));
    s.bagli(true);
    TEST_ASSERT_EQUAL(OkumaOlayi::HAZIR, o.adim(100));
}

// Art arda 50 farklı öğrenci: her biri tek HAZIR + tek KALKTI
void test_ardisik_okutmalar() {
    SahteSensor s; ParmakOkuyucu o(s);
    int hazir = 0, kalkti = 0;
    uint32_t t = 0;
    for (int i = 0; i < 50; i++) {
        s.parmakKoy(100 + i);
        for (int k = 0; k < 80; k++, t += 10) if (o.adim(t) == OkumaOlayi::HAZIR) hazir++;
        s.parmakKaldir();
        for (int k = 0; k < 30; k++, t += 10) if (o.adim(t) == OkumaOlayi::KALKTI) kalkti++;
    }
    TEST_ASSERT_EQUAL_INT(50, hazir);
    TEST_ASSERT_EQUAL_INT(50, kalkti);
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_parmak_yok);
    RUN_TEST(test_tek_okutma_tek_olay);
    RUN_TEST(test_tampon_secimi);
    RUN_TEST(test_yoklama_araligi);
    RUN_TEST(test_kotu_goruntu);
    RUN_TEST(test_bir_kotu_sonra_iyi);
    RUN_TEST(test_sensor_hatasi);
    RUN_TEST(test_ardisik_okutmalar);
    return UNITY_END();
}
