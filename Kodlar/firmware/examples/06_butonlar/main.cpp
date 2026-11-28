// 06_butonlar — BTN1/BTN2 basıldı/bırakıldı olayları, 40 ms yazılımsal debounce (D05).
#include <Arduino.h>
#include "../../src/config.h"

struct Buton { int pin; const char* ad; bool durum; bool ham; uint32_t degisim; int sayac; };
Buton butonlar[2] = {{PIN_BTN1, "BTN1", false, false, 0, 0}, {PIN_BTN2, "BTN2", false, false, 0, 0}};

void setup() {
    Serial.begin(115200);
    for (auto& b : butonlar) pinMode(b.pin, INPUT_PULLUP);
}

void loop() {
    for (auto& b : butonlar) {
        bool basili = digitalRead(b.pin) == LOW;
        if (basili != b.ham) { b.ham = basili; b.degisim = millis(); }
        if (millis() - b.degisim > 40 && b.durum != b.ham) {
            b.durum = b.ham;
            if (b.durum) b.sayac++;
            Serial.printf("%s %s (toplam basis: %d)\n", b.ad, b.durum ? "BASILDI" : "birakildi", b.sayac);
        }
    }
}
