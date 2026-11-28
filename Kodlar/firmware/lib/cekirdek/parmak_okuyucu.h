// parmak_okuyucu.h — sensörden parmak izi verisi alan, BLOKLAMAYAN durum makinesi (Adım 1).
// loop() her turda adim(millis()) çağırır. Her yoklama_ms'de bir sensöre bakılır:
//   BEKLE: parmak var mı? → GenImg → Img2Tz(tampon) → HAZIR olayı (özellik tamponda)
//          kötü görüntüde tekrar dener; max_deneme kez kötüyse KOTU_GORUNTU olayı
//   KALKMASINI_BEKLE: parmak kalkınca KALKTI olayı (aynı okutma iki kez işlenmez)
#pragma once
#include "arayuzler.h"

namespace cekirdek {

enum class OkumaOlayi {
    YOK,            // yeni bir şey yok
    HAZIR,          // görüntü alındı, özellik tampona yazıldı → arama/kayıt yapılabilir
    KOTU_GORUNTU,   // birkaç denemede görüntü alınamadı (parmağı kaldırıp tekrar koymalı)
    KALKTI,         // parmak sensörden kalktı
    SENSOR_HATASI   // sensör cevap vermiyor
};

const char* olayAdi(OkumaOlayi o);

class ParmakOkuyucu {
public:
    explicit ParmakOkuyucu(ISensor& sensor, uint32_t yoklama_ms = 100, int max_deneme = 3);

    // Bloklamaz; olay döndürür. tampon: özelliğin yazılacağı AS608 tamponu (1 veya 2)
    OkumaOlayi adim(uint32_t simdi_ms, int tampon = 1);

    bool parmakUstunde() const { return durum_ == Durum::KALKMASINI_BEKLE; }
    int sonDenemeSayisi() const { return son_deneme_; }   // son HAZIR için kaç görüntü denemesi gerekti
    void sifirla() { durum_ = Durum::BEKLE; deneme_ = 0; }

private:
    enum class Durum { BEKLE, KALKMASINI_BEKLE };
    ISensor& sensor_;
    uint32_t yoklama_ms_;
    int max_deneme_;
    Durum durum_ = Durum::BEKLE;
    bool ilk_ = true;
    uint32_t son_yoklama_ = 0;
    int deneme_ = 0;
    int son_deneme_ = 0;
};

}  // namespace cekirdek
