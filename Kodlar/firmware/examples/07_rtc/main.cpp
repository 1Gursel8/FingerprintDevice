// 07_rtc — DS3231 saat testi (D03). Seri porttan "2026-12-04 13:00" yazılırsa saat ayarlanır; her saniye saat yazılır.
#include <Arduino.h>
#include <Wire.h>
#include <RTClib.h>
#include "../../src/config.h"

RTC_DS3231 rtc;

void setup() {
    Serial.begin(115200);
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
    if (!rtc.begin()) Serial.println("RTC bulunamadi! (0x68)");
    if (rtc.lostPower()) Serial.println("RTC guc kaybetmis: saati ayarlayin");
}

void loop() {
    if (Serial.available()) {
        String s = Serial.readStringUntil('\n');
        int y, mo, d, h, mi;
        if (sscanf(s.c_str(), "%d-%d-%d %d:%d", &y, &mo, &d, &h, &mi) == 5) {
            rtc.adjust(DateTime(y, mo, d, h, mi, 0));
            Serial.println("Saat ayarlandi");
        }
    }
    DateTime t = rtc.now();
    Serial.printf("%04d-%02d-%02d %02d:%02d:%02d  sicaklik=%.1fC\n", t.year(), t.month(), t.day(), t.hour(),
                  t.minute(), t.second(), rtc.getTemperature());
    delay(1000);
}
