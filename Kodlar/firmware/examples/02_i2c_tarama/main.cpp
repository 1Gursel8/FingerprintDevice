// 02_i2c_tarama — I2C hattındaki cihazları bulur (D08). Beklenen: 0x3C (OLED), 0x57 (EEPROM), 0x68 (RTC).
#include <Arduino.h>
#include <Wire.h>
#include "../../src/config.h"

void setup() {
    Serial.begin(115200);
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
}

void loop() {
    int bulunan = 0;
    Serial.println("I2C taramasi:");
    for (uint8_t adr = 1; adr < 127; adr++) {
        Wire.beginTransmission(adr);
        if (Wire.endTransmission() == 0) {
            Serial.printf("  cihaz bulundu: 0x%02X\n", adr);
            bulunan++;
        }
    }
    Serial.printf("Toplam %d cihaz\n\n", bulunan);
    delay(3000);
}
