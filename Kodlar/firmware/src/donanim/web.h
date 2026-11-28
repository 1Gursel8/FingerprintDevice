// web.h — ESP32 Wi-Fi erişim noktası (AP) + HTTP sunucusu (Adım 7, KARARLAR Y3, Y9).
// Cihaz kendi ağını açar (WIFI_AD / WIFI_SIFRE, 192.168.4.1). Tüm /api/* istekleri lib/cekirdek/api.cpp'ye gider.
// Senkron WebServer kullanılır: istekler loop() içinde handleClient() ile işlenir → her şey tek iş parçacığında.
#pragma once
#include "cihaz.h"

namespace web {
void baslat(cekirdek::Cihaz& cihaz);     // softAP + sunucu
void adim(uint32_t ms, int64_t simdi);   // loop() her turda çağırır
}
