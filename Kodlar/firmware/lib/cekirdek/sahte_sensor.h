// sahte_sensor.h — AS608'in davranışını taklit eden sahte sensör (simülasyon ve testler için).
// "Parmak" bir tam sayı kimliğidir (sentetik parmak). Sensör gibi şablonları kendi içinde tutar:
//   parmakKoy(p) → goruntuAl/ozellikCikar → tampona p yazılır → ara() kayıtlı şablonlarda p'yi arar.
// Gerçekçi hatalar ayarlanabilir: kötü görüntü, yanlış red (FRR), yanlış kabul (FAR).
#pragma once
#include <map>
#include "arayuzler.h"
#include "rastgele.h"

namespace cekirdek {

class SahteSensor : public ISensor {
public:
    explicit SahteSensor(int kapasite = 162, uint32_t tohum = 12345);

    // --- test/simülasyon kontrolü ---
    void parmakKoy(int parmak) { parmak_ = parmak; }
    void parmakKaldir() { parmak_ = -1; }
    int parmak() const { return parmak_; }
    void bagli(bool b) { bagli_ = b; }
    void kotuGoruntuOrani(double p) { kotu_goruntu_ = p; }   // goruntuAl/ozellikCikar başarısızlığı
    void yanlisRedOrani(double p) { yanlis_red_ = p; }       // kayıtlı parmak bulunamaz
    void yanlisKabulOrani(double p) { yanlis_kabul_ = p; }   // herhangi bir parmak BAŞKA bir şablonla eşleşir
                                                             // (kayıtsız → yanlış kabul, kayıtlı → yanlış kişi)
    const std::map<int, int>& sablonlar() const { return sablonlar_; }   // id → parmak
    int komutSayisi() const { return komut_sayisi_; }
    // Sanal süre modeli: her komut AS608'in tipik süresi kadar "zaman harcar" (varsayım; gerçek sensörde ölçülmedi)
    uint32_t sanalSureMs() const { return sanal_ms_; }
    static constexpr uint32_t GORUNTU_MS = 200, OZELLIK_MS = 100, ARAMA_MS = 150, MODEL_MS = 100, KAYDET_MS = 50;

    // --- ISensor ---
    bool baslat() override { komut_sayisi_++; return bagli_; }
    int kapasite() override { return kapasite_; }
    int sablonSayisi() override { komut_sayisi_++; return (int)sablonlar_.size(); }
    bool parmakVar() override { return bagli_ && parmak_ >= 0; }
    SensorKod goruntuAl() override;
    SensorKod ozellikCikar(int tampon) override;
    AramaSonucu ara() override;
    SensorKod modelOlustur() override;
    SensorKod modelKaydet(int id) override;
    SensorKod sablonSil(int id) override;
    SensorKod tumunuSil() override { komut_sayisi_++; sablonlar_.clear(); return bagli_ ? SensorKod::TAMAM : SensorKod::ILETISIM_HATASI; }

private:
    int kapasite_;
    Rastgele rng_;
    bool bagli_ = true;
    int parmak_ = -1;          // sensördeki parmak (-1 yok)
    int goruntu_ = -1;         // son alınan görüntü (parmak kimliği)
    int tampon_[3] = {-1, -1, -1};
    int model_ = -1;           // RegModel sonucu
    double kotu_goruntu_ = 0, yanlis_red_ = 0, yanlis_kabul_ = 0;
    std::map<int, int> sablonlar_;   // şablon id → parmak kimliği
    int komut_sayisi_ = 0;
    uint32_t sanal_ms_ = 0;
};

}  // namespace cekirdek
