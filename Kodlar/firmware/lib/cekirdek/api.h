// api.h — cihazın HTTP JSON API'si (Adım 7). Saf C++: ESP32'deki WebServer da, Mac'teki sanal cihaz da
// gelen isteği bu fonksiyona verir; böylece site gerçek cihazla sanal cihazı ayırt etmez.
//
//  GET  /api/durum                 saat, mod, sensör, ekran, kayıt ilerlemesi, açık oturum özeti
//  GET  /api/olaylar?sonra=N       no > N olan en çok 100 olay (canlı akış: site son no'yu saklar, yenileri çeker)
//  GET  /api/dersler               ders listesi (öğrenci ve kayıtlı parmak sayısıyla)
//  GET  /api/ogrenciler?ders=KOD   dersin öğrencileri
//  GET  /api/tablo                 açık (ya da son) ders yoklaması / sınav tablosu; sınavda salon ve koltuklar
//  GET  /api/dosyalar?ders=KOD     ders klasöründeki dosyalar
//  GET  /api/dosya?yol=/KOD/x.csv  dosyanın kendisi (CSV)
//  POST /api/komut                 {"komut": ...} → Cihaz::komut (ders_ekle, kayit_baslat, yoklama_baslat, sinav_baslat ...)
#pragma once
#include <map>
#include <string>
#include "cihaz.h"

namespace cekirdek {

struct ApiYanit {
    int kod = 200;
    std::string tur = "application/json; charset=utf-8";
    std::string govde;
};

ApiYanit apiIsle(Cihaz& c, const std::string& yontem, const std::string& yol,
                 const std::map<std::string, std::string>& sorgu, const std::string& govde, uint32_t ms, int64_t simdi);

}  // namespace cekirdek
