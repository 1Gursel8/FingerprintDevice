// bellek_depo.h — RAM'de tutulan IDepo (birim testleri için).
#pragma once
#include <map>
#include "arayuzler.h"

namespace cekirdek {

class BellekDepo : public IDepo {
public:
    bool var(const std::string& yol) override { return dosyalar_.count(yol) > 0; }
    bool oku(const std::string& yol, std::string& icerik) override {
        auto it = dosyalar_.find(yol);
        if (it == dosyalar_.end()) return false;
        icerik = it->second;
        return true;
    }
    bool yaz(const std::string& yol, const std::string& icerik) override { dosyalar_[yol] = icerik; return true; }
    bool ekle(const std::string& yol, const std::string& satir) override { dosyalar_[yol] += satir; return true; }
    bool sil(const std::string& yol) override { return dosyalar_.erase(yol) > 0; }
    std::vector<std::string> listele(const std::string& klasor) override {
        std::vector<std::string> adlar;
        std::string onek = klasor.back() == '/' ? klasor : klasor + "/";
        for (auto& kv : dosyalar_)
            if (kv.first.compare(0, onek.size(), onek) == 0 && kv.first.find('/', onek.size()) == std::string::npos)
                adlar.push_back(kv.first.substr(onek.size()));
        return adlar;
    }
    const std::map<std::string, std::string>& hepsi() const { return dosyalar_; }

private:
    std::map<std::string, std::string> dosyalar_;
};

}  // namespace cekirdek
