// desen.h — LED ve buzzer zaman desenleri ile ekran metni yardımcıları (saf C++, Adım 4).
// ESP32'deki OLED/LED/buzzer sürücüsü her loop() turunda desenDurumu() sonucunu pinlere uygular;
// aynı fonksiyon Mac'te test edilip zaman çizelgesi olarak çizilir.
#pragma once
#include <cstdint>
#include <string>
#include "arayuzler.h"

namespace cekirdek {

struct CikisDurumu {
    uint8_t r = 0, g = 0, b = 0;   // LED PWM değerleri (0–255, ortak katot: büyük = parlak)
    bool buzzer = false;           // true: öt
    bool operator==(const CikisDurumu& o) const { return r == o.r && g == o.g && b == o.b && buzzer == o.buzzer; }
    bool operator!=(const CikisDurumu& o) const { return !(*this == o); }
};

constexpr uint32_t YANIP_SONME_MS = 250;   // kırmızı LED: 250 ms yanık, 250 ms sönük
constexpr uint32_t BIP_KISA_MS = 100;
constexpr uint32_t ALARM_PERIYOT_MS = 400; // alarm: 200 ms öt, 200 ms sus
constexpr uint32_t ALARM_SURE_MS = 2000;   // süresiz mesajda alarm en çok bu kadar çalar

void renkDegeri(Renk renk, uint8_t& r, uint8_t& g, uint8_t& b);

// Mesaj gösterilmeye başladıktan 'gecen_ms' sonra LED ve buzzer ne durumda olmalı?
CikisDurumu desenDurumu(const Mesaj& m, uint32_t gecen_ms);

// UTF-8 metni en çok 'harf' karaktere kısaltır; harfin ortasından bölmez, kısaltınca sonuna '.' koyar
std::string kisalt(const std::string& metin, size_t harf);
size_t harfSayisi(const std::string& metin);   // UTF-8 karakter sayısı

}  // namespace cekirdek
