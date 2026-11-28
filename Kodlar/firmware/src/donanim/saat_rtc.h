// saat_rtc.h — DS3231 gerçek zaman saati: yerel saati "saf" epoch saniye olarak verir/ayarlar.
#pragma once
#include <cstdint>

namespace saat {
bool baslat();                // Wire zaten başlatılmış olmalı
int64_t simdi();              // RTC yoksa 2000-01-01'den itibaren (geçersiz sayılır, "Saati eşitle" gerekir)
void ayarla(int64_t epoch);   // RTC'ye yazar
bool var();
}
