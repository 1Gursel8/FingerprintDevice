// zaman.h — epoch saniye ↔ tarih/saat metni dönüşümleri.
// Cihaz yerel saati (Türkiye) "saf" epoch olarak tutar: saat dilimi hesabı yoktur.
// time.h'e bağımlı değildir; ESP32 ve Mac'te aynı sonucu verir.
#pragma once
#include <cstdint>
#include <string>

namespace cekirdek {

struct TarihSaat {
    int yil = 1970, ay = 1, gun = 1, saat = 0, dakika = 0, saniye = 0;
};

int64_t epochYap(const TarihSaat& t);          // TarihSaat → epoch saniye
TarihSaat tarihSaat(int64_t epoch);           // epoch saniye → TarihSaat

std::string saatMetni(int64_t epoch);          // "13:05"
std::string tarihSaatMetni(int64_t epoch);     // "2026-12-04 13:05:09"
std::string dosyaDamgasi(int64_t epoch);       // "20261204_1305" (dosya adı için)

// "2026-12-04 13:05" veya "2026-12-04T13:05[:SS]" metnini çözer. Hatalıysa false.
bool metindenEpoch(const std::string& metin, int64_t& epoch);

}  // namespace cekirdek
