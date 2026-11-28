// oled_geri_bildirim.h — gerçek geri bildirim: SSD1306 OLED (U8g2) + RGB LED (LEDC PWM) + aktif buzzer.
#pragma once
#include <U8g2lib.h>
#include "arayuzler.h"
#include "desen.h"

class OledGeriBildirim : public cekirdek::IGeriBildirim {
public:
    OledGeriBildirim();
    bool baslat();   // I2C, OLED, LEDC kanalları, buzzer pini
    void goster(const cekirdek::Mesaj& m, uint32_t simdi_ms) override;
    void guncelle(uint32_t simdi_ms) override;   // LED/buzzer desenini pinlere uygular

private:
    U8G2_SSD1306_128X64_NONAME_F_HW_I2C oled_;
    cekirdek::Mesaj mesaj_;
    uint32_t baslangic_ms_ = 0;
    cekirdek::CikisDurumu son_;
    bool ilk_ = true;
};
