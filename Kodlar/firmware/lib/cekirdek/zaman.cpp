// zaman.cpp — takvim hesabı (Howard Hinnant'ın days_from_civil / civil_from_days algoritması).
#include "zaman.h"
#include <cstdio>

namespace cekirdek {

// Gregoryen tarihten 1970-01-01'e göre gün sayısı
static int64_t gunlerSivildan(int y, int m, int d) {
    y -= m <= 2;
    const int64_t era = (y >= 0 ? y : y - 399) / 400;
    const unsigned yoe = static_cast<unsigned>(y - era * 400);
    const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
    const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    return era * 146097 + static_cast<int64_t>(doe) - 719468;
}

int64_t epochYap(const TarihSaat& t) {
    return gunlerSivildan(t.yil, t.ay, t.gun) * 86400 + t.saat * 3600 + t.dakika * 60 + t.saniye;
}

TarihSaat tarihSaat(int64_t epoch) {
    int64_t gunler = epoch / 86400;
    int64_t kalan = epoch % 86400;
    if (kalan < 0) { kalan += 86400; gunler -= 1; }
    gunler += 719468;
    const int64_t era = (gunler >= 0 ? gunler : gunler - 146096) / 146097;
    const unsigned doe = static_cast<unsigned>(gunler - era * 146097);
    const unsigned yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    const int64_t y = static_cast<int64_t>(yoe) + era * 400;
    const unsigned doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    const unsigned mp = (5 * doy + 2) / 153;
    TarihSaat t;
    t.gun = static_cast<int>(doy - (153 * mp + 2) / 5 + 1);
    t.ay = static_cast<int>(mp < 10 ? mp + 3 : mp - 9);
    t.yil = static_cast<int>(y + (t.ay <= 2));
    t.saat = static_cast<int>(kalan / 3600);
    t.dakika = static_cast<int>((kalan % 3600) / 60);
    t.saniye = static_cast<int>(kalan % 60);
    return t;
}

std::string saatMetni(int64_t epoch) {
    TarihSaat t = tarihSaat(epoch);
    char b[8];
    snprintf(b, sizeof b, "%02d:%02d", t.saat, t.dakika);
    return b;
}

std::string tarihSaatMetni(int64_t epoch) {
    TarihSaat t = tarihSaat(epoch);
    char b[24];
    snprintf(b, sizeof b, "%04d-%02d-%02d %02d:%02d:%02d", t.yil, t.ay, t.gun, t.saat, t.dakika, t.saniye);
    return b;
}

std::string dosyaDamgasi(int64_t epoch) {
    TarihSaat t = tarihSaat(epoch);
    char b[16];
    snprintf(b, sizeof b, "%04d%02d%02d_%02d%02d", t.yil, t.ay, t.gun, t.saat, t.dakika);
    return b;
}

bool metindenEpoch(const std::string& metin, int64_t& epoch) {
    TarihSaat t;
    char ayrac = 0;
    int n = sscanf(metin.c_str(), "%d-%d-%d%c%d:%d:%d", &t.yil, &t.ay, &t.gun, &ayrac, &t.saat, &t.dakika, &t.saniye);
    if (n < 6 || (ayrac != ' ' && ayrac != 'T')) return false;
    if (n == 6) t.saniye = 0;
    if (t.ay < 1 || t.ay > 12 || t.gun < 1 || t.gun > 31 || t.saat > 23 || t.dakika > 59 || t.saniye > 59)
        return false;
    epoch = epochYap(t);
    return true;
}

}  // namespace cekirdek
