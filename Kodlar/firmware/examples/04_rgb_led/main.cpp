// 04_rgb_led — RGB LED renk testi (D04): kırmızı, yeşil, mavi, sarı, sönük mavi, kapalı.
#include <Arduino.h>
#include "../../src/config.h"

void renk(uint8_t r, uint8_t g, uint8_t b, const char* ad) {
    ledcWrite(LEDC_KANAL_R, r);
    ledcWrite(LEDC_KANAL_G, g);
    ledcWrite(LEDC_KANAL_B, b);
    Serial.println(ad);
    delay(1500);
}

void setup() {
    Serial.begin(115200);
    ledcSetup(LEDC_KANAL_R, LEDC_FREKANS, LEDC_BIT); ledcAttachPin(PIN_LED_R, LEDC_KANAL_R);
    ledcSetup(LEDC_KANAL_G, LEDC_FREKANS, LEDC_BIT); ledcAttachPin(PIN_LED_G, LEDC_KANAL_G);
    ledcSetup(LEDC_KANAL_B, LEDC_FREKANS, LEDC_BIT); ledcAttachPin(PIN_LED_B, LEDC_KANAL_B);
}

void loop() {
    renk(255, 0, 0, "kirmizi");
    renk(0, 255, 0, "yesil");
    renk(0, 0, 255, "mavi");
    renk(255, 120, 0, "sari");
    renk(0, 0, 30, "sonuk mavi");
    renk(0, 0, 0, "kapali");
}
