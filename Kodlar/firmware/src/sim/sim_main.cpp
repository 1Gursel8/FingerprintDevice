// sim_main.cpp — Mac'te çalışan SANAL ESP32.
//   program deney <ad> ...   : sentetik veriyle toplu deney (CSV → stdout) — Adım 1–6 raporları
//   program [seçenekler]     : HTTP sunuculu sanal cihaz (Adım 7). Gerçek cihazla AYNI çekirdek ve AYNI API
//                              (lib/cekirdek/api.cpp); yalnız sensör sahte, dosyalar Mac'te bir klasörde.
// Seçenekler:
//   --port 8080              dinlenecek port (yalnız 127.0.0.1)
//   --klasor sim_cihaz       cihazın dosya sistemi yerine kullanılacak klasör
//   --hazir <ogrenciler.csv> sentetik dersleri yükler ve tüm öğrencilerin parmaklarını kaydeder (demo için)
//   --saat "2026-12-04 12:50" sanal saatin başlangıcı (yoksa Mac saati)
//   --hiz 1                  sanal zamanın hızı (ör. 30 → 1 sn'de 30 sn geçer)
// Sanal cihaza özel komutlar (POST /api/komut):
//   {"komut":"sahte_okut","parmak":11001}  → 0,3 sn sonra parmak sensöre konur, 0,8 sn sonra kaldırılır
//   {"komut":"sahte_okut","numara":"99011001"} → o öğrencinin parmağı
//   {"komut":"zaman_ilerlet","saniye":600}  → sanal saati ileri alır
//   {"komut":"hiz","deger":30}              → zaman hızını değiştirir
#ifdef _WIN32   // Windows: Winsock (sim_windows.py bağlayıcıya ws2_32 ekler)
#ifndef _WIN32_WINNT
#define _WIN32_WINNT 0x0600
#endif
#define NOMINMAX
#include <winsock2.h>
#include <ws2tcpip.h>
using Soket = SOCKET;
static void soketKapat(Soket s) { closesocket(s); }
static int soketBekle(WSAPOLLFD* p, int ms) { return WSAPoll(p, 1, ms); }
using SoketOlay = WSAPOLLFD;
#else
#include <arpa/inet.h>
#include <netinet/in.h>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>
using Soket = int;
static void soketKapat(Soket s) { close(s); }
static int soketBekle(pollfd* p, int ms) { return poll(p, 1, ms); }
using SoketOlay = pollfd;
#endif
#include <ArduinoJson.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <map>
#include <string>
#include "api.h"
#include "cihaz.h"
#include "deneyler.h"
#include "disk_depo.h"
#include "sahte_geri_bildirim.h"
#include "sahte_sensor.h"
#include "sim_ortak.h"
#include "zaman.h"

using namespace cekirdek;

// ---------------- sanal saat ----------------
struct SanalSaat {
    double hiz = 1.0;
    double sanal_ms = 0;          // cihazın millis() karşılığı
    int64_t epoch_taban = 0;      // sanal_ms = 0 anındaki epoch
    std::chrono::steady_clock::time_point son = std::chrono::steady_clock::now();
    void ilerle() {
        auto t = std::chrono::steady_clock::now();
        sanal_ms += std::chrono::duration<double, std::milli>(t - son).count() * hiz;
        son = t;
    }
    uint32_t ms() const { return (uint32_t)sanal_ms; }
    int64_t simdi() const { return epoch_taban + (int64_t)(sanal_ms / 1000.0); }
    void ayarla(int64_t epoch) { epoch_taban = epoch - (int64_t)(sanal_ms / 1000.0); }
};

// Mac'in yerel saati (saf epoch olarak)
static int64_t yerelSimdi() {
    time_t t = time(nullptr);
    struct tm y;
#ifdef _WIN32
    localtime_s(&y, &t);
#else
    localtime_r(&t, &y);
#endif
    return epochYap({y.tm_year + 1900, y.tm_mon + 1, y.tm_mday, y.tm_hour, y.tm_min, y.tm_sec});
}

// ---------------- HTTP yardımcıları ----------------
static std::string urlCoz(const std::string& s) {
    std::string r;
    for (size_t i = 0; i < s.size(); i++) {
        if (s[i] == '+') r += ' ';
        else if (s[i] == '%' && i + 2 < s.size()) { r += (char)std::strtol(s.substr(i + 1, 2).c_str(), nullptr, 16); i += 2; }
        else r += s[i];
    }
    return r;
}

static const char* durumMetni(int kod) {
    switch (kod) { case 200: return "OK"; case 400: return "Bad Request"; case 404: return "Not Found"; default: return "Error"; }
}

static void yanitGonder(Soket fd, int kod, const std::string& tur, const std::string& govde) {
    std::string h = "HTTP/1.1 " + std::to_string(kod) + " " + durumMetni(kod) + "\r\nContent-Type: " + tur +
                    "\r\nContent-Length: " + std::to_string(govde.size()) +
                    "\r\nAccess-Control-Allow-Origin: *\r\nConnection: close\r\n\r\n";
    std::string t = h + govde;
    size_t gonderilen = 0;
    while (gonderilen < t.size()) {
        auto n = send(fd, t.data() + gonderilen, (int)(t.size() - gonderilen), 0);
        if (n <= 0) break;
        gonderilen += (size_t)n;
    }
}

// Tek bir isteği okur: yöntem, yol, sorgu, gövde
static bool istekOku(Soket fd, std::string& yontem, std::string& yol, std::map<std::string, std::string>& sorgu,
                     std::string& govde) {
    std::string veri;
    char tampon[4096];
    size_t baslik_sonu = std::string::npos;
    size_t uzunluk = 0;
    for (int tur = 0; tur < 200; tur++) {
        auto n = recv(fd, tampon, (int)sizeof tampon, 0);
        if (n <= 0) return false;
        veri.append(tampon, (size_t)n);
        if (baslik_sonu == std::string::npos) {
            baslik_sonu = veri.find("\r\n\r\n");
            if (baslik_sonu != std::string::npos) {
                size_t cl = veri.find("Content-Length:");
                if (cl == std::string::npos) cl = veri.find("content-length:");
                if (cl != std::string::npos && cl < baslik_sonu) uzunluk = std::strtoul(veri.c_str() + cl + 15, nullptr, 10);
            }
        }
        if (baslik_sonu != std::string::npos && veri.size() >= baslik_sonu + 4 + uzunluk) break;
    }
    if (baslik_sonu == std::string::npos) return false;
    size_t b1 = veri.find(' '), b2 = veri.find(' ', b1 + 1);
    yontem = veri.substr(0, b1);
    std::string hedef = veri.substr(b1 + 1, b2 - b1 - 1);
    size_t soru = hedef.find('?');
    yol = hedef.substr(0, soru);
    if (soru != std::string::npos) {
        std::string q = hedef.substr(soru + 1);
        size_t bas = 0;
        while (bas <= q.size()) {
            size_t son = q.find('&', bas);
            if (son == std::string::npos) son = q.size();
            std::string p = q.substr(bas, son - bas);
            size_t esit = p.find('=');
            if (esit != std::string::npos) sorgu[urlCoz(p.substr(0, esit))] = urlCoz(p.substr(esit + 1));
            bas = son + 1;
        }
    }
    govde = veri.substr(baslik_sonu + 4, uzunluk);
    return true;
}

// ---------------- demo hazırlığı ----------------
// Sentetik dersleri yükler, her öğrencinin parmağını doğrudan sensöre ve şablon tablosuna kaydeder (Kayıt Modu'nun
// yapacağını hızlıca yapar). Böylece site açıldığında her şey hazırdır.
static void hazirla(Cihaz& c, SahteSensor& s, const std::string& veri, uint32_t ms, int64_t simdi) {
    auto liste = sentetikOku(veri);
    dersYukle(c, liste, "BLM4021", "Gömülü Sistemler", ms, simdi);
    dersYukle(c, liste, "BLM3011", "Mikroişlemciler", ms, simdi);
    int id = 1;
    for (auto& o : liste) {
        if (c.veri().numaraninSablonu(o.numara) > 0) continue;
        s.parmakKoy(parmakNo(o.numara));
        s.goruntuAl(); s.ozellikCikar(1); s.goruntuAl(); s.ozellikCikar(2); s.modelOlustur(); s.modelKaydet(id);
        s.parmakKaldir();
        c.veri().sablonEkle({id, o.numara, o.ad, o.soyad});
        id++;
    }
    for (const char* kod : {"BLM4021", "BLM3011"}) {
        auto ogr = c.veri().ogrenciler(kod);
        for (auto& o : ogr) o.sablon_id = c.veri().numaraninSablonu(o.numara);
        c.veri().ogrencileriYaz(kod, ogr);
    }
}

// Sanal cihaza özel komutlar; işlendiyse true
// Sahte okutma sırası: sensörde parmak varsa önce kaldırılır (gerçekte iki öğrenci arasında parmak kalkar)
struct SahteParmak {
    int bekleyen = -1;      // konacak parmak
    uint32_t koy_ms = 0;    // ne zaman konacak
    uint32_t kaldir_ms = 0; // ne zaman kaldırılacak
};

static bool simKomutu(const std::string& govde, SahteSensor& sensor, SanalSaat& saat, SahteParmak& sp,
                      Cihaz& c, std::string& cevap) {
    JsonDocument d;
    if (deserializeJson(d, govde)) return false;
    std::string k = d["komut"] | "";
    JsonDocument y;
    if (k == "sahte_okut") {
        int parmak = d["parmak"] | -1;
        std::string numara = d["numara"] | "";
        if (!numara.empty()) parmak = parmakNo(numara);
        if (parmak < 0) { y["ok"] = false; y["mesaj"] = "parmak ya da numara gerekli"; }
        else {
            if (sensor.parmak() >= 0) { sensor.parmakKaldir(); sp.kaldir_ms = 0; }
            sp.bekleyen = parmak;
            sp.koy_ms = saat.ms() + 300;
            y["ok"] = true; y["mesaj"] = "parmak " + std::to_string(parmak) + " okutuluyor";
        }
    } else if (k == "zaman_ilerlet") {
        int sn = d["saniye"] | 0;
        saat.epoch_taban += sn;
        y["ok"] = true; y["mesaj"] = "saat: " + tarihSaatMetni(saat.simdi());
    } else if (k == "hiz") {
        saat.hiz = d["deger"] | 1.0;
        y["ok"] = true; y["mesaj"] = "hız: " + std::to_string(saat.hiz);
    } else if (k == "sim_bilgi") {
        y["ok"] = true; y["sanal"] = true; y["hiz"] = saat.hiz; y["saat"] = tarihSaatMetni(saat.simdi());
        y["sablon"] = (int)sensor.sablonlar().size();
        (void)c;
    } else {
        return false;
    }
    serializeJson(y, cevap);
    return true;
}

int main(int argc, char** argv) {
    if (argc >= 2 && std::strcmp(argv[1], "deney") == 0) return deneyCalistir(argc, argv);

#ifdef _WIN32
    WSADATA wsa;
    if (WSAStartup(MAKEWORD(2, 2), &wsa) != 0) { std::fprintf(stderr, "Winsock baslatilamadi\n"); return 1; }
    SetConsoleOutputCP(CP_UTF8);   // Türkçe harfler
#endif
    int port = 8080;
    std::string klasor = "sim_cihaz", hazir, saat_metni;
    double hiz = 1.0;
    for (int i = 1; i + 1 < argc; i += 2) {
        std::string a = argv[i];
        if (a == "--port") port = std::atoi(argv[i + 1]);
        else if (a == "--klasor") klasor = argv[i + 1];
        else if (a == "--hazir") hazir = argv[i + 1];
        else if (a == "--saat") saat_metni = argv[i + 1];
        else if (a == "--hiz") hiz = std::atof(argv[i + 1]);
    }

    SanalSaat saat;
    saat.hiz = hiz;
    int64_t bas = yerelSimdi();
    if (!saat_metni.empty()) metindenEpoch(saat_metni, bas);
    saat.ayarla(bas);

    SahteSensor sensor(162, (uint32_t)bas);
    DiskDepo depo(klasor);
    SahteGeriBildirim gb;
    Cihaz cihaz(sensor, gb, depo);
    cihaz.agBilgisi("Yoklama-D1 (sanal)", "127.0.0.1:" + std::to_string(port));
    cihaz.saatAyarlayici([&](int64_t e) { saat.ayarla(e); });
    if (!hazir.empty() && cihaz.veri().dersler().empty()) hazirla(cihaz, sensor, hazir, saat.ms(), saat.simdi());
    // Not: sahte sensörün şablonları RAM'dedir; sanal cihaz yeniden başlatılırsa --hazir ile yeniden yüklenir
    if (!hazir.empty() && sensor.sablonlar().empty()) {
        for (auto& o : cihaz.veri().sablonlar()) {
            sensor.parmakKoy(parmakNo(o.numara));
            sensor.goruntuAl(); sensor.ozellikCikar(1); sensor.goruntuAl(); sensor.ozellikCikar(2);
            sensor.modelOlustur(); sensor.modelKaydet(o.sablon_id); sensor.parmakKaldir();
        }
    }
    cihaz.baslat(saat.ms(), saat.simdi());

    Soket dinle = socket(AF_INET, SOCK_STREAM, 0);
#ifndef _WIN32   // Windows'ta SO_REUSEADDR aynı portu iki programın açmasına izin verir; kullanılmaz
    int evet = 1;
    setsockopt(dinle, SOL_SOCKET, SO_REUSEADDR, &evet, sizeof evet);
#endif
    sockaddr_in adr{};
    adr.sin_family = AF_INET;
    adr.sin_port = htons((uint16_t)port);
    adr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (bind(dinle, (sockaddr*)&adr, sizeof adr) != 0 || listen(dinle, 16) != 0) {
        std::fprintf(stderr, "port %d açılamadı\n", port);
        return 1;
    }
    std::printf("Sanal cihaz hazır: http://127.0.0.1:%d  (klasör: %s, saat: %s, hız: %.1f)\n", port, klasor.c_str(),
                tarihSaatMetni(saat.simdi()).c_str(), saat.hiz);
    std::fflush(stdout);

    SahteParmak sp;
    while (true) {
        SoketOlay p{dinle, POLLIN, 0};
        if (soketBekle(&p, 5) > 0) {   // 5 ms: cihaz döngüsü sık çalışsın
            Soket fd = accept(dinle, nullptr, nullptr);
            if (fd != (Soket)-1) {
                std::string yontem, yol, govde;
                std::map<std::string, std::string> sorgu;
                saat.ilerle();
                if (istekOku(fd, yontem, yol, sorgu, govde)) {
                    std::string cevap;
                    if (yontem == "POST" && yol == "/api/komut" && simKomutu(govde, sensor, saat, sp, cihaz, cevap))
                        yanitGonder(fd, 200, "application/json; charset=utf-8", cevap);
                    else {
                        ApiYanit y = apiIsle(cihaz, yontem, yol, sorgu, govde, saat.ms(), saat.simdi());
                        yanitGonder(fd, y.kod, y.tur, y.govde);
                    }
                }
                soketKapat(fd);
            }
        }
        saat.ilerle();
        if (sp.bekleyen >= 0 && saat.ms() >= sp.koy_ms) {
            sensor.parmakKoy(sp.bekleyen);
            sp.kaldir_ms = saat.ms() + 800;
            sp.bekleyen = -1;
        }
        if (sp.kaldir_ms && saat.ms() >= sp.kaldir_ms) { sensor.parmakKaldir(); sp.kaldir_ms = 0; }
        cihaz.adim(saat.ms(), saat.simdi());
    }
}
