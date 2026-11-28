// oled_geri_bildirim.cpp — ekran çizimi ve LED/buzzer desenlerinin pinlere uygulanması.
#include "oled_geri_bildirim.h"
#include <Arduino.h>
#include <Wire.h>
#include "config.h"

OledGeriBildirim::OledGeriBildirim() : oled_(U8G2_R0, U8X8_PIN_NONE) {}

bool OledGeriBildirim::baslat() {
    ledcSetup(LEDC_KANAL_R, LEDC_FREKANS, LEDC_BIT); ledcAttachPin(PIN_LED_R, LEDC_KANAL_R);
    ledcSetup(LEDC_KANAL_G, LEDC_FREKANS, LEDC_BIT); ledcAttachPin(PIN_LED_G, LEDC_KANAL_G);
    ledcSetup(LEDC_KANAL_B, LEDC_FREKANS, LEDC_BIT); ledcAttachPin(PIN_LED_B, LEDC_KANAL_B);
    pinMode(PIN_BUZZER, OUTPUT);
    digitalWrite(PIN_BUZZER, !BUZZER_AKTIF_SEVIYE);
    oled_.setI2CAddress(OLED_ADRES * 2);   // U8g2 8 bit adres ister
    bool ok = oled_.begin();
    oled_.enableUTF8Print();
    return ok;
}

// 128x64 ekran: büyük metin yoksa 4 satır (6x13 Türkçe font, satır başına en çok 21 harf);
// büyük metin varsa (ör. koltuk "C4") üstte 2 satır + altta büyük punto
void OledGeriBildirim::goster(const cekirdek::Mesaj& m, uint32_t simdi_ms) {
    mesaj_ = m;
    baslangic_ms_ = simdi_ms;
    oled_.clearBuffer();
    oled_.setFont(u8g2_font_6x13_te);
    int satir_sayisi = m.buyuk.empty() ? 4 : 2;
    for (int i = 0; i < satir_sayisi; i++) {
        oled_.setCursor(0, 13 + i * 16);
        oled_.print(cekirdek::kisalt(m.satir[i], 21).c_str());
    }
    if (!m.buyuk.empty()) {
        oled_.setFont(u8g2_font_logisoso24_tr);
        oled_.setCursor(0, 62);
        oled_.print(m.buyuk.c_str());
    }
    oled_.sendBuffer();
    ilk_ = true;
    guncelle(simdi_ms);
}

void OledGeriBildirim::guncelle(uint32_t simdi_ms) {
    cekirdek::CikisDurumu c = cekirdek::desenDurumu(mesaj_, simdi_ms - baslangic_ms_);
    if (!ilk_ && c == son_) return;   // değişiklik yoksa pinlere yazma
    ledcWrite(LEDC_KANAL_R, c.r);
    ledcWrite(LEDC_KANAL_G, c.g);
    ledcWrite(LEDC_KANAL_B, c.b);
    digitalWrite(PIN_BUZZER, c.buzzer ? BUZZER_AKTIF_SEVIYE : !BUZZER_AKTIF_SEVIYE);
    son_ = c;
    ilk_ = false;
}
