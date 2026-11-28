// web.cpp — WiFi.softAP + WebServer; isteği apiIsle()'ye çevirir.
#include "web.h"
#include <WebServer.h>
#include <WiFi.h>
#include <map>
#include "api.h"
#include "config.h"

namespace web {

static WebServer sunucu(80);
static cekirdek::Cihaz* cihaz_ = nullptr;
static uint32_t ms_ = 0;
static int64_t simdi_ = 0;

// Her istek: yöntem + yol + sorgu parametreleri + gövde → apiIsle → cevap
static void istek() {
    std::map<std::string, std::string> sorgu;
    for (int i = 0; i < sunucu.args(); i++)
        if (sunucu.argName(i) != "plain") sorgu[sunucu.argName(i).c_str()] = sunucu.arg(i).c_str();
    std::string govde = sunucu.hasArg("plain") ? sunucu.arg("plain").c_str() : "";
    const char* yontem = sunucu.method() == HTTP_POST ? "POST" : (sunucu.method() == HTTP_GET ? "GET" : "OTHER");
    if (sunucu.method() == HTTP_OPTIONS) {   // tarayıcı ön kontrolü
        sunucu.sendHeader("Access-Control-Allow-Origin", "*");
        sunucu.sendHeader("Access-Control-Allow-Headers", "Content-Type");
        sunucu.send(204);
        return;
    }
    cekirdek::ApiYanit y = cekirdek::apiIsle(*cihaz_, yontem, sunucu.uri().c_str(), sorgu, govde, ms_, simdi_);
    sunucu.sendHeader("Access-Control-Allow-Origin", "*");
    sunucu.send(y.kod, y.tur.c_str(), y.govde.c_str());
}

void baslat(cekirdek::Cihaz& cihaz) {
    cihaz_ = &cihaz;
    WiFi.mode(WIFI_AP);
    WiFi.softAP(WIFI_AD, WIFI_SIFRE);
    cihaz.agBilgisi(WIFI_AD, WiFi.softAPIP().toString().c_str());
    sunucu.onNotFound(istek);   // tüm yollar tek işleyiciye
    sunucu.begin();
}

void adim(uint32_t ms, int64_t simdi) {
    ms_ = ms;
    simdi_ = simdi;
    sunucu.handleClient();
}

}  // namespace web
