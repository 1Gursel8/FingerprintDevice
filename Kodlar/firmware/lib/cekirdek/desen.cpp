// desen.cpp — LED/buzzer desenleri ve UTF-8 kısaltma.
#include "desen.h"

namespace cekirdek {

void renkDegeri(Renk renk, uint8_t& r, uint8_t& g, uint8_t& b) {
    r = g = b = 0;
    switch (renk) {
        case Renk::YESIL: g = 255; break;
        case Renk::KIRMIZI: r = 255; break;
        case Renk::MAVI: b = 255; break;
        case Renk::SARI: r = 255; g = 120; break;
        case Renk::SONUK_MAVI: b = 30; break;
        case Renk::KAPALI: break;
    }
}

CikisDurumu desenDurumu(const Mesaj& m, uint32_t gecen_ms) {
    CikisDurumu c;
    // LED
    bool yanik = m.led == LedDesen::SABIT ||
                 (m.led == LedDesen::YANIP_SONME && (gecen_ms / YANIP_SONME_MS) % 2 == 0);
    if (yanik) renkDegeri(m.renk, c.r, c.g, c.b);
    // Buzzer
    switch (m.bip) {
        case BipDesen::KISA: c.buzzer = gecen_ms < BIP_KISA_MS; break;
        case BipDesen::IKI_KISA:
            c.buzzer = gecen_ms < BIP_KISA_MS || (gecen_ms >= 2 * BIP_KISA_MS && gecen_ms < 3 * BIP_KISA_MS);
            break;
        case BipDesen::ALARM: {
            uint32_t sure = m.sure_ms ? m.sure_ms : ALARM_SURE_MS;
            c.buzzer = gecen_ms < sure && (gecen_ms % ALARM_PERIYOT_MS) < ALARM_PERIYOT_MS / 2;
            break;
        }
        case BipDesen::SESSIZ: break;
    }
    return c;
}

size_t harfSayisi(const std::string& metin) {
    size_t n = 0;
    for (unsigned char c : metin)
        if ((c & 0xC0) != 0x80) n++;   // devam baytı değilse yeni harf
    return n;
}

std::string kisalt(const std::string& metin, size_t harf) {
    if (harfSayisi(metin) <= harf || harf == 0) return metin;
    std::string s;
    size_t n = 0;
    for (size_t i = 0; i < metin.size(); i++) {
        unsigned char c = (unsigned char)metin[i];
        if ((c & 0xC0) != 0x80) {
            if (n == harf - 1) break;   // son yer '.' için
            n++;
        }
        s += metin[i];
    }
    while (!s.empty() && s.back() == ' ') s.pop_back();
    return s + ".";
}

}  // namespace cekirdek
