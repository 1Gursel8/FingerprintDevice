// as608_sensor.h — gerçek AS608 sürücüsü: ISensor arayüzünü Adafruit Fingerprint kütüphanesiyle uygular.
#pragma once
#include <Adafruit_Fingerprint.h>
#include "arayuzler.h"

class As608Sensor : public cekirdek::ISensor {
public:
    As608Sensor();
    bool baslat() override;
    int kapasite() override { return kapasite_; }
    int sablonSayisi() override;
    bool parmakVar() override;
    cekirdek::SensorKod goruntuAl() override;
    cekirdek::SensorKod ozellikCikar(int tampon) override;
    cekirdek::AramaSonucu ara() override;
    cekirdek::SensorKod modelOlustur() override;
    cekirdek::SensorKod modelKaydet(int id) override;
    cekirdek::SensorKod sablonSil(int id) override;
    cekirdek::SensorKod tumunuSil() override;

private:
    Adafruit_Fingerprint parmak_;
    int kapasite_ = 162;
};
