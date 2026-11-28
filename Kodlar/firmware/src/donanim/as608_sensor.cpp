// as608_sensor.cpp — AS608 UART komutlarını çekirdeğin SensorKod türüne çevirir.
#include "as608_sensor.h"
#include <Arduino.h>
#include "config.h"

using cekirdek::SensorKod;

// Adafruit dönüş kodunu çekirdeğin koduna çevirir
static SensorKod kodCevir(uint8_t k) {
    switch (k) {
        case FINGERPRINT_OK: return SensorKod::TAMAM;
        case FINGERPRINT_NOFINGER: return SensorKod::PARMAK_YOK;
        case FINGERPRINT_NOTFOUND: return SensorKod::BULUNAMADI;
        case FINGERPRINT_ENROLLMISMATCH: return SensorKod::UYUSMADI;
        case FINGERPRINT_BADLOCATION: return SensorKod::DOLU;
        case FINGERPRINT_PACKETRECIEVEERR:
        case FINGERPRINT_TIMEOUT:
        case FINGERPRINT_BADPACKET: return SensorKod::ILETISIM_HATASI;
        default: return SensorKod::GORUNTU_KOTU;   // IMAGEFAIL, IMAGEMESS, FEATUREFAIL, INVALIDIMAGE...
    }
}

As608Sensor::As608Sensor() : parmak_(&Serial2) {}

// UART2'yi açar, şifreyi doğrular, kapasiteyi okur
bool As608Sensor::baslat() {
    pinMode(PIN_FP_TOUCH, INPUT_PULLDOWN);
    Serial2.begin(FP_BAUD, SERIAL_8N1, PIN_FP_RX, PIN_FP_TX);
    parmak_.begin(FP_BAUD);
    if (!parmak_.verifyPassword()) return false;
    if (parmak_.getParameters() == FINGERPRINT_OK && parmak_.capacity > 0) kapasite_ = parmak_.capacity;
    return true;
}

int As608Sensor::sablonSayisi() {
    return parmak_.getTemplateCount() == FINGERPRINT_OK ? parmak_.templateCount : -1;
}

// TOUCH pini varsa onunla (hızlı, UART meşgul edilmez), yoksa görüntü denemesiyle
bool As608Sensor::parmakVar() {
#if FP_TOUCH_VAR
    return digitalRead(PIN_FP_TOUCH) == FP_TOUCH_AKTIF_SEVIYE;
#else
    return parmak_.getImage() != FINGERPRINT_NOFINGER;
#endif
}

SensorKod As608Sensor::goruntuAl() { return kodCevir(parmak_.getImage()); }
SensorKod As608Sensor::ozellikCikar(int tampon) { return kodCevir(parmak_.image2Tz(tampon)); }

cekirdek::AramaSonucu As608Sensor::ara() {
    cekirdek::AramaSonucu s;
    s.kod = kodCevir(parmak_.fingerSearch(1));
    if (s.kod == SensorKod::TAMAM) {
        s.sablon_id = parmak_.fingerID;
        s.skor = parmak_.confidence;
    }
    return s;
}

SensorKod As608Sensor::modelOlustur() { return kodCevir(parmak_.createModel()); }
SensorKod As608Sensor::modelKaydet(int id) { return kodCevir(parmak_.storeModel(id)); }
SensorKod As608Sensor::sablonSil(int id) { return kodCevir(parmak_.deleteModel(id)); }
SensorKod As608Sensor::tumunuSil() { return kodCevir(parmak_.emptyDatabase()); }
