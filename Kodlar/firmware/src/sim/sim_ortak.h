// sim_ortak.h — sanal cihaz ve deneylerin ortak yardımcıları: sentetik öğrenci CSV'si, dersleri cihaza yükleme.
#pragma once
#include <string>
#include <vector>
#include "cihaz.h"

struct SentetikOgrenci {
    std::string numara, ad, soyad;
    std::vector<std::string> dersler;
};

std::vector<SentetikOgrenci> sentetikOku(const std::string& yol);   // numara;ad;soyad;dersler(|)
// Sentetik öğrencinin sanal parmak kimliği (numaranın son 5 hanesi): sahte sensöre konan "parmak"
int parmakNo(const std::string& numara);
// Bir dersi (kod, ad) sentetik listedeki öğrencileriyle cihaza "ders_ekle" komutuyla yükler
std::string dersYukle(cekirdek::Cihaz& c, const std::vector<SentetikOgrenci>& liste, const std::string& kod,
                      const std::string& ad, uint32_t ms, int64_t simdi);
