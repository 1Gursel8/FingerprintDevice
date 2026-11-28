// 05_buzzer — buzzer aktif seviye ve bip testi (D06). Açılışta sessiz olmalı; sonra kısa, iki kısa, uzun bip.
#include <Arduino.h>
#include "../../src/config.h"

void bip(int ms) {
    digitalWrite(PIN_BUZZER, BUZZER_AKTIF_SEVIYE);
    delay(ms);
    digitalWrite(PIN_BUZZER, !BUZZER_AKTIF_SEVIYE);
}

void setup() {
    pinMode(PIN_BUZZER, OUTPUT);
    digitalWrite(PIN_BUZZER, !BUZZER_AKTIF_SEVIYE);  // önce sessiz
    Serial.begin(115200);
    Serial.println("Buzzer: 3 sn sessiz bekleniyor (ses varsa BUZZER_AKTIF_SEVIYE ters)");
    delay(3000);
}

void loop() {
    Serial.println("kisa bip"); bip(80); delay(1000);
    Serial.println("iki kisa bip"); bip(80); delay(120); bip(80); delay(1000);
    Serial.println("uzun bip"); bip(600); delay(2000);
}
