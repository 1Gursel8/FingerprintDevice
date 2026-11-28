// tanima.cpp — sensör araması + şablon tablosu ile öğrenci bulma.
#include "tanima.h"

namespace cekirdek {

static const uint32_t SONUC_MS = 2500;   // tanıma sonucunun ekranda kalma süresi

const char* tanimaKodAdi(TanimaKod k) {
    switch (k) {
        case TanimaKod::TANINDI: return "TANINDI";
        case TanimaKod::TANINMADI: return "TANINMADI";
        case TanimaKod::SAHIPSIZ_SABLON: return "SAHIPSIZ_SABLON";
        case TanimaKod::SENSOR_HATASI: return "SENSOR_HATASI";
    }
    return "?";
}

TanimaSonucu tani(ISensor& sensor, Veri& veri) {
    TanimaSonucu s;
    AramaSonucu a = sensor.ara();
    if (a.kod == SensorKod::ILETISIM_HATASI) { s.kod = TanimaKod::SENSOR_HATASI; return s; }
    if (a.kod != SensorKod::TAMAM) { s.kod = TanimaKod::TANINMADI; return s; }
    s.sablon_id = a.sablon_id;
    s.skor = a.skor;
    s.kod = veri.sablonSahibi(a.sablon_id, s.ogrenci) ? TanimaKod::TANINDI : TanimaKod::SAHIPSIZ_SABLON;
    return s;
}

bool derseKayitli(Veri& veri, const std::string& ders, const std::string& numara) {
    for (auto& o : veri.ogrenciler(ders))
        if (o.numara == numara) return true;
    return false;
}

Mesaj tanimaMesaji(const TanimaSonucu& s, const std::string& saat) {
    switch (s.kod) {
        case TanimaKod::TANINDI:
            return mesajYap(Renk::YESIL, LedDesen::SABIT, BipDesen::SESSIZ, SONUC_MS, s.ogrenci.adSoyad(),
                            s.ogrenci.numara, "EŞLEŞME VAR", saat);
        case TanimaKod::SAHIPSIZ_SABLON:
            return mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, SONUC_MS, "EŞLEŞME YOK",
                            "Şablon " + std::to_string(s.sablon_id), "kayıtta bulunamadı", saat);
        case TanimaKod::SENSOR_HATASI:
            return mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, SONUC_MS, "SENSÖR HATASI", "", "",
                            saat);
        default:
            return mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, SONUC_MS, "EŞLEŞME YOK",
                            "Parmak izi", "tanınmadı", saat);
    }
}

}  // namespace cekirdek
