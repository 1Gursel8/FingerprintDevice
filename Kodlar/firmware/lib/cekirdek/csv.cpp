// csv.cpp — basit CSV yardımcıları.
#include "csv.h"

namespace cekirdek {

Satir alanlaraBol(const std::string& satir, char ayrac) {
    Satir alanlar;
    std::string alan;
    for (char c : satir) {
        if (c == ayrac) { alanlar.push_back(alan); alan.clear(); }
        else if (c != '\r') alan += c;
    }
    alanlar.push_back(alan);
    return alanlar;
}

std::string alanlariBirlestir(const Satir& alanlar, char ayrac) {
    std::string s;
    for (size_t i = 0; i < alanlar.size(); ++i) {
        if (i) s += ayrac;
        s += alanlar[i];
    }
    return s;
}

std::vector<Satir> csvCoz(const std::string& icerik) {
    std::vector<Satir> satirlar;
    size_t bas = 0;
    // UTF-8 BOM varsa atla
    if (icerik.size() >= 3 && (unsigned char)icerik[0] == 0xEF && (unsigned char)icerik[1] == 0xBB &&
        (unsigned char)icerik[2] == 0xBF)
        bas = 3;
    while (bas < icerik.size()) {
        size_t son = icerik.find('\n', bas);
        if (son == std::string::npos) son = icerik.size();
        std::string satir = icerik.substr(bas, son - bas);
        if (!satir.empty() && satir.back() == '\r') satir.pop_back();
        if (!satir.empty()) satirlar.push_back(alanlaraBol(satir));
        bas = son + 1;
    }
    return satirlar;
}

std::string csvYaz(const std::vector<Satir>& satirlar) {
    std::string s;
    for (const auto& satir : satirlar) {
        s += alanlariBirlestir(satir);
        s += '\n';
    }
    return s;
}

std::string alanTemizle(const std::string& s) {
    std::string t;
    for (char c : s)
        if (c != ';' && c != '\n' && c != '\r') t += c;
    // baştaki/sondaki boşlukları at
    size_t a = t.find_first_not_of(' ');
    if (a == std::string::npos) return "";
    size_t b = t.find_last_not_of(' ');
    return t.substr(a, b - a + 1);
}

}  // namespace cekirdek
