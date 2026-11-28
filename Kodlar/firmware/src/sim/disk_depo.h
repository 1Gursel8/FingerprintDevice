// disk_depo.h — Mac diskinde bir klasörü cihazın dosya sistemi gibi kullanan IDepo (sanal cihaz için).
#pragma once
#include <string>
#include "arayuzler.h"

class DiskDepo : public cekirdek::IDepo {
public:
    explicit DiskDepo(const std::string& kok);
    bool var(const std::string& yol) override;
    bool oku(const std::string& yol, std::string& icerik) override;
    bool yaz(const std::string& yol, const std::string& icerik) override;
    bool ekle(const std::string& yol, const std::string& satir) override;
    bool sil(const std::string& yol) override;
    std::vector<std::string> listele(const std::string& klasor) override;

private:
    std::string tam(const std::string& yol) const { return kok_ + yol; }
    std::string kok_;
};
