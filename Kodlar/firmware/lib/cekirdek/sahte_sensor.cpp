// sahte_sensor.cpp — AS608 taklidi.
#include "sahte_sensor.h"
#include <iterator>

namespace cekirdek {

SahteSensor::SahteSensor(int kapasite, uint32_t tohum) : kapasite_(kapasite), rng_(tohum) {}

// GenImg: parmak yoksa PARMAK_YOK; belirli olasılıkla kötü görüntü
SensorKod SahteSensor::goruntuAl() {
    komut_sayisi_++;
    sanal_ms_ += GORUNTU_MS;
    if (!bagli_) return SensorKod::ILETISIM_HATASI;
    if (parmak_ < 0) return SensorKod::PARMAK_YOK;
    if (rng_.ondalik() < kotu_goruntu_) { goruntu_ = -1; return SensorKod::GORUNTU_KOTU; }
    goruntu_ = parmak_;
    return SensorKod::TAMAM;
}

// Img2Tz: son görüntüden özellik çıkarıp tampona yazar
SensorKod SahteSensor::ozellikCikar(int tampon) {
    komut_sayisi_++;
    sanal_ms_ += OZELLIK_MS;
    if (!bagli_) return SensorKod::ILETISIM_HATASI;
    if (tampon < 1 || tampon > 2 || goruntu_ < 0) return SensorKod::GORUNTU_KOTU;
    tampon_[tampon] = goruntu_;
    return SensorKod::TAMAM;
}

// Search: tampon 1'deki parmağı kayıtlı şablonlarda arar
AramaSonucu SahteSensor::ara() {
    komut_sayisi_++;
    sanal_ms_ += ARAMA_MS;
    AramaSonucu s;
    if (!bagli_) { s.kod = SensorKod::ILETISIM_HATASI; return s; }
    int p = tampon_[1];
    for (auto& kv : sablonlar_) {
        if (kv.second == p) {
            if (rng_.ondalik() < yanlis_red_) break;     // yanlış red: bulunamadı
            s.kod = SensorKod::TAMAM;
            s.sablon_id = kv.first;
            s.skor = 80 + (int)rng_.aralik(170);        // gerçek eşleşme: 80..249
            return s;
        }
    }
    bool kayitli = false;
    for (auto& kv : sablonlar_) if (kv.second == p) kayitli = true;
    if (!kayitli && !sablonlar_.empty() && rng_.ondalik() < yanlis_kabul_) {
        auto it = sablonlar_.begin();
        std::advance(it, rng_.aralik((uint32_t)sablonlar_.size()));
        s.kod = SensorKod::TAMAM;
        s.sablon_id = it->first;
        s.skor = 50 + (int)rng_.aralik(20);             // yanlış kabul: düşük skor
        return s;
    }
    s.kod = SensorKod::BULUNAMADI;
    return s;
}

// RegModel: iki tampon aynı parmaksa model oluşur
SensorKod SahteSensor::modelOlustur() {
    komut_sayisi_++;
    sanal_ms_ += MODEL_MS;
    if (!bagli_) return SensorKod::ILETISIM_HATASI;
    if (tampon_[1] < 0 || tampon_[1] != tampon_[2]) { model_ = -1; return SensorKod::UYUSMADI; }
    model_ = tampon_[1];
    return SensorKod::TAMAM;
}

// Store: modeli verilen numaraya yazar
SensorKod SahteSensor::modelKaydet(int id) {
    komut_sayisi_++;
    sanal_ms_ += KAYDET_MS;
    if (!bagli_) return SensorKod::ILETISIM_HATASI;
    if (model_ < 0) return SensorKod::UYUSMADI;
    if (id < 1 || id > kapasite_) return SensorKod::DOLU;
    sablonlar_[id] = model_;
    return SensorKod::TAMAM;
}

SensorKod SahteSensor::sablonSil(int id) {
    komut_sayisi_++;
    if (!bagli_) return SensorKod::ILETISIM_HATASI;
    sablonlar_.erase(id);
    return SensorKod::TAMAM;
}

}  // namespace cekirdek
