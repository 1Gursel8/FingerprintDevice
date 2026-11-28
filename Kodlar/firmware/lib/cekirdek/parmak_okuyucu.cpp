// parmak_okuyucu.cpp — bloklamayan parmak okuma durum makinesi.
#include "parmak_okuyucu.h"

namespace cekirdek {

const char* olayAdi(OkumaOlayi o) {
    switch (o) {
        case OkumaOlayi::YOK: return "YOK";
        case OkumaOlayi::HAZIR: return "HAZIR";
        case OkumaOlayi::KOTU_GORUNTU: return "KOTU_GORUNTU";
        case OkumaOlayi::KALKTI: return "KALKTI";
        case OkumaOlayi::SENSOR_HATASI: return "SENSOR_HATASI";
    }
    return "?";
}

ParmakOkuyucu::ParmakOkuyucu(ISensor& sensor, uint32_t yoklama_ms, int max_deneme)
    : sensor_(sensor), yoklama_ms_(yoklama_ms), max_deneme_(max_deneme) {}

OkumaOlayi ParmakOkuyucu::adim(uint32_t simdi_ms, int tampon) {
    // Sensöre her yoklama_ms'de bir bakılır (UART'ı boşuna meşgul etmemek için)
    if (!ilk_ && simdi_ms - son_yoklama_ < yoklama_ms_) return OkumaOlayi::YOK;
    ilk_ = false;
    son_yoklama_ = simdi_ms;

    if (durum_ == Durum::KALKMASINI_BEKLE) {
        if (sensor_.parmakVar()) return OkumaOlayi::YOK;
        durum_ = Durum::BEKLE;
        return OkumaOlayi::KALKTI;
    }

    // BEKLE: parmak yoksa denemeleri sıfırla
    if (!sensor_.parmakVar()) { deneme_ = 0; return OkumaOlayi::YOK; }

    SensorKod g = sensor_.goruntuAl();
    if (g == SensorKod::ILETISIM_HATASI) return OkumaOlayi::SENSOR_HATASI;
    if (g == SensorKod::PARMAK_YOK) return OkumaOlayi::YOK;
    if (g == SensorKod::TAMAM) g = sensor_.ozellikCikar(tampon);
    if (g == SensorKod::ILETISIM_HATASI) return OkumaOlayi::SENSOR_HATASI;

    deneme_++;
    if (g == SensorKod::TAMAM) {
        son_deneme_ = deneme_;
        deneme_ = 0;
        durum_ = Durum::KALKMASINI_BEKLE;
        return OkumaOlayi::HAZIR;
    }
    // Kötü görüntü: birkaç kez tekrar dene, olmazsa kullanıcıdan parmağı yeniden koymasını iste
    if (deneme_ >= max_deneme_) {
        son_deneme_ = deneme_;
        deneme_ = 0;
        durum_ = Durum::KALKMASINI_BEKLE;
        return OkumaOlayi::KOTU_GORUNTU;
    }
    return OkumaOlayi::YOK;
}

}  // namespace cekirdek
