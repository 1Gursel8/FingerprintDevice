// 03_oled — OLED ve Türkçe harf testi (D02). Ekranda Türkçe metin ve büyük puntoyla koltuk adı görünmeli.
#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>
#include "../../src/config.h"

U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled(U8G2_R0, U8X8_PIN_NONE);

void setup() {
    Serial.begin(115200);
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
    oled.setI2CAddress(OLED_ADRES * 2);
    oled.begin();
    oled.enableUTF8Print();
}

void loop() {
    oled.clearBuffer();
    oled.setFont(u8g2_font_6x13_te);
    oled.setCursor(0, 12); oled.print("ÇĞİÖŞÜ çğıöşü");
    oled.setCursor(0, 26); oled.print("Ahmet Yılmaz GELDİ");
    oled.setFont(u8g2_font_logisoso24_tr);
    oled.setCursor(0, 60); oled.print("C4");
    oled.sendBuffer();
    Serial.println("OLED: Turkce metin ve 'C4' cizildi");
    delay(2000);
}
