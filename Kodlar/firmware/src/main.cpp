// main.cpp — ESP32 ana programı.
// Adım 7: Cihaz (BEKLEME/tanıma, KAYIT, DERS yoklama, SINAV), OLED + RGB LED + buzzer, DS3231 saat, butonlar,
// Wi-Fi erişim noktası + HTTP JSON API (Mac'teki Streamlit sitesi buna bağlanır).
// Seri porttan JSON komut: {"komut":"ders_ekle",...} / {"komut":"kayit_baslat","ders":"BLM4021"} /
//   {"komut":"saat_ayarla","zaman":"2026-12-04 13:00"} ...
#include <Arduino.h>
#include <Wire.h>
#include <map>
#include "api.h"
#include "cihaz.h"
#include "config.h"
#include "donanim/littlefs_depo.h"
#include "donanim/oled_geri_bildirim.h"
#include "donanim/saat_rtc.h"
#include "donanim/web.h"

#ifdef SAHTE_SENSOR
#include "sahte_sensor.h"
cekirdek::SahteSensor sensor;   // seri porttan "parmak <n>" / "kaldir"
#else
#include "donanim/as608_sensor.h"
As608Sensor sensor;
#endif

LittleFsDepo depo;
OledGeriBildirim geriBildirim;
cekirdek::Cihaz cihaz(sensor, geriBildirim, depo);

// Basit buton okuyucu: 40 ms debounce, basılma anında bir kez true
struct Buton {
    int pin; bool durum = false, ham = false; uint32_t degisim = 0;
    bool basildi(uint32_t ms) {
        bool b = digitalRead(pin) == LOW;
        if (b != ham) { ham = b; degisim = ms; }
        if (ms - degisim > 40 && durum != ham) { durum = ham; return durum; }
        return false;
    }
};
Buton btn1{PIN_BTN1}, btn2{PIN_BTN2};

// Seri porttan gelen satırı işler
void seriKomut(const String& s) {
#ifdef SAHTE_SENSOR
    if (s.startsWith("parmak ")) { sensor.parmakKoy(s.substring(7).toInt()); return; }
    if (s == "kaldir") { sensor.parmakKaldir(); return; }
#endif
    if (s.startsWith("GET /api/")) {   // seri porttan API (donanım testleri için)
        std::map<std::string, std::string> sorgu;
        String yol = s.substring(4);
        int q = yol.indexOf('?');
        if (q >= 0) {
            String p = yol.substring(q + 1);
            int e = p.indexOf('=');
            if (e > 0) sorgu[p.substring(0, e).c_str()] = p.substring(e + 1).c_str();
            yol = yol.substring(0, q);
        }
        Serial.println(cekirdek::apiIsle(cihaz, "GET", yol.c_str(), sorgu, "", millis(), saat::simdi()).govde.c_str());
        return;
    }
    if (s.startsWith("{")) {
        Serial.println(cihaz.komut(s.c_str(), millis(), saat::simdi()).c_str());
        return;
    }
    if (s == "durum")
        Serial.printf("mod=%s sensor=%d rtc=%d sablon=%d son_olay=%ld bos_bellek=%u\n", cekirdek::modAdi(cihaz.mod()),
                      cihaz.sensorOk(), saat::var(), sensor.sablonSayisi(), cihaz.sonOlayNo(), ESP.getFreeHeap());
}

void setup() {
    pinMode(PIN_BUZZER, OUTPUT);
    digitalWrite(PIN_BUZZER, !BUZZER_AKTIF_SEVIYE);   // buzzer açılışta hemen sessiz
    Serial.begin(115200);
    Serial.setTimeout(20);
    Serial.println("\nParmak izi yoklama cihazi");
    pinMode(PIN_BTN1, INPUT_PULLUP);
    pinMode(PIN_BTN2, INPUT_PULLUP);
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
    if (!depo.baslat()) Serial.println("LittleFS ACILAMADI");
    if (!geriBildirim.baslat()) Serial.println("OLED BULUNAMADI");
    if (!saat::baslat()) Serial.println("RTC BULUNAMADI (yedek saat)");
    cihaz.saatAyarlayici([](int64_t e) { saat::ayarla(e); });
    cihaz.tohumKaynagi([] { return (uint32_t)esp_random(); });   // sınav planı için donanım rastgele sayısı
    cihaz.baslat(millis(), saat::simdi());
    web::baslat(cihaz);
    Serial.printf("Wi-Fi: %s  ->  http://192.168.4.1/api/durum\n", WIFI_AD);
}

void loop() {
    uint32_t ms = millis();
    int64_t simdi = saat::simdi();
    if (Serial.available()) {
        String s = Serial.readStringUntil('\n');
        s.trim();
        if (s.length()) seriKomut(s);
    }
    if (btn1.basildi(ms)) cihaz.buton(1, ms, simdi);
    if (btn2.basildi(ms)) cihaz.buton(2, ms, simdi);
    web::adim(ms, simdi);
    cihaz.adim(ms, simdi);
}
