// sim_ortak.cpp — sentetik veri yardımcıları.
#include "sim_ortak.h"
#include <ArduinoJson.h>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include "csv.h"

std::vector<SentetikOgrenci> sentetikOku(const std::string& yol) {
    std::vector<SentetikOgrenci> liste;
    std::ifstream f(yol);
    std::stringstream ss;
    ss << f.rdbuf();
    auto satirlar = cekirdek::csvCoz(ss.str());
    for (size_t i = 1; i < satirlar.size(); i++) {
        auto& s = satirlar[i];
        if (s.size() < 4) continue;
        liste.push_back({s[0], s[1], s[2], cekirdek::alanlaraBol(s[3], '|')});
    }
    return liste;
}

int parmakNo(const std::string& numara) { return (int)(std::atoll(numara.c_str()) % 100000); }

std::string dersYukle(cekirdek::Cihaz& c, const std::vector<SentetikOgrenci>& liste, const std::string& kod,
                      const std::string& ad, uint32_t ms, int64_t simdi) {
    JsonDocument d;
    d["komut"] = "ders_ekle";
    d["kod"] = kod;
    d["ad"] = ad;
    JsonArray a = d["ogrenciler"].to<JsonArray>();
    for (auto& o : liste)
        for (auto& k : o.dersler)
            if (k == kod) {
                JsonObject x = a.add<JsonObject>();
                x["numara"] = o.numara; x["ad"] = o.ad; x["soyad"] = o.soyad;
            }
    std::string json;
    serializeJson(d, json);
    return c.komut(json, ms, simdi);
}
