// littlefs_depo.h — ESP32 dahili flash'ında LittleFS ile IDepo.
#pragma once
#include "arayuzler.h"

class LittleFsDepo : public cekirdek::IDepo {
public:
    bool baslat();   // LittleFS.begin(true): bozuksa biçimlendirir
    bool var(const std::string& yol) override;
    bool oku(const std::string& yol, std::string& icerik) override;
    bool yaz(const std::string& yol, const std::string& icerik) override;
    bool ekle(const std::string& yol, const std::string& satir) override;
    bool sil(const std::string& yol) override;
    std::vector<std::string> listele(const std::string& klasor) override;
    bool satirlariOku(const std::string& yol, const std::function<void(const std::string&)>& f) override;
};
