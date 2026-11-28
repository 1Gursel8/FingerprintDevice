// 08_as608 — AS608 parmak izi sensörü testi (D07).
// Açılışta: şifre doğrulama, kapasite, şablon sayısı. Sonra seri port komutları:
//   k <id>  : <id> numarasına parmak kaydet (iki okutma)
//   a       : parmak ara (eşleşen şablon ve skor)
//   s <id>  : şablonu sil
//   t       : TOUCH pininin seviyesini 5 sn boyunca yazdır
#include <Arduino.h>
#include <Adafruit_Fingerprint.h>
#include "../../src/config.h"

Adafruit_Fingerprint parmak(&Serial2);

// Parmak koyulup görüntü alınana kadar bekler (yalnız test programında bloklayıcı)
bool goruntuBekle(uint8_t tampon) {
    Serial.println("  parmagi koyun...");
    while (parmak.getImage() != FINGERPRINT_OK) delay(100);
    uint8_t s = parmak.image2Tz(tampon);
    Serial.printf("  image2Tz(%d) = %d\n", tampon, s);
    return s == FINGERPRINT_OK;
}

void kaydet(int id) {
    if (!goruntuBekle(1)) return;
    Serial.println("  parmagi kaldirin");
    while (parmak.getImage() != FINGERPRINT_NOFINGER) delay(100);
    if (!goruntuBekle(2)) return;
    uint8_t s = parmak.createModel();
    Serial.printf("  createModel = %d (0 = iki okutma ayni parmak)\n", s);
    if (s != FINGERPRINT_OK) return;
    s = parmak.storeModel(id);
    Serial.printf("  storeModel(%d) = %d\n", id, s);
}

void ara() {
    if (!goruntuBekle(1)) return;
    uint32_t t0 = millis();
    uint8_t s = parmak.fingerSearch();
    if (s == FINGERPRINT_OK)
        Serial.printf("  BULUNDU: id=%d skor=%d (arama %lu ms)\n", parmak.fingerID, parmak.confidence, millis() - t0);
    else
        Serial.printf("  bulunamadi (kod %d)\n", s);
}

void setup() {
    Serial.begin(115200);
    pinMode(PIN_FP_TOUCH, INPUT_PULLDOWN);
    Serial2.begin(FP_BAUD, SERIAL_8N1, PIN_FP_RX, PIN_FP_TX);
    parmak.begin(FP_BAUD);
    delay(200);
    if (parmak.verifyPassword()) Serial.println("AS608 bulundu, sifre dogru");
    else Serial.println("AS608 CEVAP VERMIYOR: TX/RX yer degistirin, 3V3 ve GND kontrol edin");
    parmak.getParameters();
    parmak.getTemplateCount();
    Serial.printf("kapasite=%d  kayitli sablon=%d  guvenlik=%d\n", parmak.capacity, parmak.templateCount,
                  parmak.security_level);
    Serial.println("Komutlar: k <id> | a | s <id> | t");
}

void loop() {
    if (!Serial.available()) return;
    String s = Serial.readStringUntil('\n');
    s.trim();
    if (s.startsWith("k ")) kaydet(s.substring(2).toInt());
    else if (s == "a") ara();
    else if (s.startsWith("s ")) Serial.printf("  deleteModel = %d\n", parmak.deleteModel(s.substring(2).toInt()));
    else if (s == "t")
        for (int i = 0; i < 25; i++) { Serial.printf("  TOUCH=%d\n", digitalRead(PIN_FP_TOUCH)); delay(200); }
}
