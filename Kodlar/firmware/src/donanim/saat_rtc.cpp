// saat_rtc.cpp — RTClib ile DS3231. RTC bulunamazsa millis() tabanlı yedek saat kullanılır.
#include "saat_rtc.h"
#include <Arduino.h>
#include <RTClib.h>

namespace saat {

static RTC_DS3231 rtc;
static bool rtc_var = false;
static int64_t yedek_fark = 946684800LL;   // 2000-01-01: RTC yoksa saat eşitlenene kadar "geçersiz" görünür

bool baslat() {
    rtc_var = rtc.begin();
    return rtc_var;
}

int64_t simdi() {
    if (rtc_var) return (int64_t)rtc.now().unixtime();   // RTClib: saat dilimsiz → yerel saat olarak kullanılır
    return yedek_fark + millis() / 1000;
}

void ayarla(int64_t epoch) {
    if (rtc_var) rtc.adjust(DateTime((uint32_t)epoch));
    else yedek_fark = epoch - millis() / 1000;
}

bool var() { return rtc_var; }

}  // namespace saat
