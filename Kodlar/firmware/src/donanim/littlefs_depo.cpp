// littlefs_depo.cpp — LittleFS dosya işlemleri; yazarken üst klasör yoksa oluşturulur.
#include "littlefs_depo.h"
#include <FS.h>
#include <LittleFS.h>

// "/BLM4021/ogrenciler.csv" için "/BLM4021" klasörünü oluşturur
static void klasorHazirla(const std::string& yol) {
    size_t p = yol.find_last_of('/');
    if (p == 0 || p == std::string::npos) return;
    std::string k = yol.substr(0, p);
    if (!LittleFS.exists(k.c_str())) LittleFS.mkdir(k.c_str());
}

bool LittleFsDepo::baslat() { return LittleFS.begin(true); }

bool LittleFsDepo::var(const std::string& yol) { return LittleFS.exists(yol.c_str()); }

bool LittleFsDepo::oku(const std::string& yol, std::string& icerik) {
    File f = LittleFS.open(yol.c_str(), "r");
    if (!f || f.isDirectory()) return false;
    icerik.clear();
    icerik.reserve(f.size());
    char tampon[256];
    while (f.available()) {
        size_t n = f.read((uint8_t*)tampon, sizeof tampon);
        icerik.append(tampon, n);
    }
    f.close();
    return true;
}

bool LittleFsDepo::yaz(const std::string& yol, const std::string& icerik) {
    klasorHazirla(yol);
    File f = LittleFS.open(yol.c_str(), "w");
    if (!f) return false;
    size_t n = f.write((const uint8_t*)icerik.data(), icerik.size());
    f.close();
    return n == icerik.size();
}

bool LittleFsDepo::ekle(const std::string& yol, const std::string& satir) {
    klasorHazirla(yol);
    File f = LittleFS.open(yol.c_str(), "a");
    if (!f) return false;
    size_t n = f.write((const uint8_t*)satir.data(), satir.size());
    f.close();
    return n == satir.size();
}

bool LittleFsDepo::sil(const std::string& yol) { return LittleFS.remove(yol.c_str()); }

// Akışla satır satır okuma: büyük dosya (ör. sinav_gecmisi.csv) RAM'e tek seferde alınmaz
bool LittleFsDepo::satirlariOku(const std::string& yol, const std::function<void(const std::string&)>& f) {
    File d = LittleFS.open(yol.c_str(), "r");
    if (!d || d.isDirectory()) return false;
    while (d.available()) {
        String s = d.readStringUntil('\n');
        s.trim();
        if (s.length()) f(std::string(s.c_str()));
    }
    d.close();
    return true;
}

std::vector<std::string> LittleFsDepo::listele(const std::string& klasor) {
    std::vector<std::string> adlar;
    File k = LittleFS.open(klasor.c_str());
    if (!k || !k.isDirectory()) return adlar;
    for (File f = k.openNextFile(); f; f = k.openNextFile())
        if (!f.isDirectory()) adlar.push_back(f.name());
    return adlar;
}
