// sahte_geri_bildirim.h — ekrana gelen mesajları kaydeden IGeriBildirim (testler ve sanal cihaz için).
#pragma once
#include <vector>
#include "arayuzler.h"

namespace cekirdek {

class SahteGeriBildirim : public IGeriBildirim {
public:
    struct Kayit { uint32_t ms; Mesaj m; };
    void goster(const Mesaj& m, uint32_t simdi_ms) override { gecmis.push_back({simdi_ms, m}); }
    void guncelle(uint32_t) override {}
    const Mesaj& son() const { return gecmis.back().m; }
    std::vector<Kayit> gecmis;
};

}  // namespace cekirdek
