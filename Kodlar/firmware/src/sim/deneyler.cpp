// deneyler.cpp — sentetik veriyle toplu simülasyon deneyleri (CSV'yi stdout'a yazar).
// Kullanım: program deney <ad> [parametreler]   — Python test betikleri bu çıktıyı tablo/grafiğe çevirir.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include "deneyler.h"
#include "parmak_okuyucu.h"
#include "rastgele.h"
#include "sahte_sensor.h"
#include "sahte_geri_bildirim.h"
#include "cihaz.h"
#include "disk_depo.h"
#include "sim_ortak.h"
#include "bellek_depo.h"
#include "desen.h"
#include "tanima.h"
#include <utility>
#include <algorithm>
#include "zaman.h"
#include "ders_yoklama.h"
#include "oturma.h"
#include "sinav.h"
#include <fstream>
#include <chrono>

using namespace cekirdek;

// ---------------- Adım 1: okuma deneyi ----------------
// Kötü görüntü oranı farklı olan senaryolarda N okutma: başarı, deneme sayısı, gecikme (sanal ms).
static void deneyOkuma(int n) {
    std::printf("kotu_oran,deneme,sonuc,gecikme_ms,goruntu_denemesi,kalkti\n");
    const double oranlar[] = {0.0, 0.1, 0.2, 0.3, 0.5};
    for (double oran : oranlar) {
        for (int i = 0; i < n; i++) {
            SahteSensor s(162, 1000 + i * 7 + (uint32_t)(oran * 100));
            s.kotuGoruntuOrani(oran);
            ParmakOkuyucu o(s, 100, 3);
            Rastgele r(5000 + i);
            uint32_t t = r.aralik(100);              // yoklama fazı rastgele
            const uint32_t t0 = t + 20 + r.aralik(100);  // parmak konma anı (yoklamaya göre rastgele faz)
            const uint32_t tut = 600 + r.aralik(1000);  // parmağı tutma süresi 0,6–1,6 sn
            const char* sonuc = "OKUNAMADI";
            long gecikme = -1;
            int deneme = 0;
            bool kalkti = false;
            while (t < t0 + tut + 400) {
                if (t >= t0 && t < t0 + tut) s.parmakKoy(i); else s.parmakKaldir();
                uint32_t once = s.sanalSureMs();
                OkumaOlayi e = o.adim(t, 1);
                t += 5 + (s.sanalSureMs() - once);   // komutların süresi kadar zaman geçer
                if (e == OkumaOlayi::HAZIR && gecikme < 0) { sonuc = "HAZIR"; gecikme = (long)(t - t0); deneme = o.sonDenemeSayisi(); }
                if (e == OkumaOlayi::KOTU_GORUNTU && gecikme < 0) { sonuc = "KOTU_GORUNTU"; gecikme = (long)(t - t0); deneme = o.sonDenemeSayisi(); }
                if (e == OkumaOlayi::KALKTI) kalkti = true;
            }
            std::printf("%.1f,%d,%s,%ld,%d,%d\n", oran, i, sonuc, gecikme, deneme, kalkti ? 1 : 0);
        }
    }
}

// ---------------- Adım 1: zaman çizelgesi ----------------
// Tek bir senaryonun 10 ms çözünürlüklü izi: 3 okutma (iyi, 2 kötü + iyi, hep kötü).
static void deneyCizelge() {
    std::printf("t_ms,parmak,olay\n");
    SahteSensor s(162, 3);
    ParmakOkuyucu o(s, 100, 3);
    for (uint32_t t = 0; t <= 6000; t += 10) {
        bool parmak = (t >= 300 && t < 1300) || (t >= 2000 && t < 3400) || (t >= 4200 && t < 5400);
        if (parmak) s.parmakKoy(1); else s.parmakKaldir();
        // 2. okutmada ilk iki görüntü kötü, 3. okutmada hep kötü
        if (t >= 2000 && t < 2200) s.kotuGoruntuOrani(1.0);
        else if (t >= 4200 && t < 5400) s.kotuGoruntuOrani(1.0);
        else s.kotuGoruntuOrani(0.0);
        OkumaOlayi e = o.adim(t, 1);
        std::printf("%u,%d,%s\n", t, parmak ? 1 : 0, olayAdi(e));
    }
}

// ---------------- Adım 2: kayıt deneyi ----------------
// İki dersin sıralı kaydı; gerçekçi aksaklıklar: %15 kötü görüntü, %10 ikinci okutmada başka parmak,
// %5 öğrenci gelmedi (atlanır). Cihaz dosyaları <klasor>/cihaz altına yazılır.
static void deneyKayit(const std::string& veri, const std::string& klasor, uint32_t tohum) {
    SahteSensor sensor(162, tohum);
    sensor.kotuGoruntuOrani(0.15);
    DiskDepo depo(klasor + "/cihaz");
    SahteGeriBildirim gb;
    Cihaz c(sensor, gb, depo);
    Rastgele r(tohum * 31 + 7);
    uint32_t ms = 0;
    const int64_t simdi = 1796372400;   // 2026-12-04 08:20
    c.baslat(ms, simdi);
    auto liste = sentetikOku(veri);
    auto bekle = [&](uint32_t sure) { for (uint32_t t = 0; t < sure; t += 10) c.adim(ms += 10, simdi); };
    auto okut = [&](int parmak) {
        sensor.parmakKoy(parmak); bekle(500 + r.aralik(500));
        sensor.parmakKaldir(); bekle(300 + r.aralik(400));
    };
    std::ofstream ekran(klasor + "/ekran_gunlugu.txt");
    std::printf("ders,sira,numara,ad_soyad,sonuc,okutma,hatali,sure_ms,sablon\n");
    const char* dersler[][2] = {{"BLM4021", "Gömülü Sistemler"}, {"BLM3011", "Mikroişlemciler"}};
    for (auto& ders : dersler) {
        dersYukle(c, liste, ders[0], ders[1], ms, simdi);
        c.komut(std::string("{\"komut\":\"kayit_baslat\",\"ders\":\"") + ders[0] + "\"}", ms, simdi);
        int sira = 0;
        while (c.kayit().aktif()) {
            KayitDurumu d0 = c.kayit().durum();
            const std::string numara = d0.ogrenci.numara;
            const uint32_t bas = ms;
            const size_t ekran_bas = gb.gecmis.size();
            int okutma = 0;
            std::string sonuc = "KAYDEDILDI";
            if (r.ondalik() < 0.05) {
                c.komut("{\"komut\":\"kayit_atla\"}", ms, simdi);
                sonuc = "ATLANDI";
            } else {
                int guvenlik = 0;
                while (c.kayit().aktif() && c.kayit().durum().ogrenci.numara == numara && guvenlik++ < 40) {
                    KayitAdim a = c.kayit().durum().adim;
                    int p = parmakNo(numara);
                    if (a == KayitAdim::OKUT2 && r.ondalik() < 0.10) p += 500000;   // başka parmak
                    okut(p);
                    okutma++;
                }
            }
            const KayitDurumu& d = c.kayit().durum();
            int hatali = d.hatali_okutma - d0.hatali_okutma;
            if (sira < 3) {   // ilk 3 öğrencinin ekran mesajları
                for (size_t i = ekran_bas; i < gb.gecmis.size(); i++) {
                    auto& m = gb.gecmis[i].m;
                    ekran << ders[0] << " t=" << gb.gecmis[i].ms << "ms | " << m.satir[0] << " | " << m.satir[1]
                          << " | " << m.satir[2] << " | " << m.satir[3] << "\n";
                }
            }
            std::printf("%s,%d,%s,%s,%s,%d,%d,%u,%d\n", ders[0], d0.sira + 1, numara.c_str(),
                        d0.ogrenci.adSoyad().c_str(), sonuc.c_str(), okutma, hatali, ms - bas,
                        c.veri().numaraninSablonu(numara));
            sira++;
        }
        c.komut("{\"komut\":\"kayit_bitir\"}", ms, simdi);
    }
    // sensörün içindeki şablon tablosu (yalnız simülasyonda görülebilir)
    std::ofstream st(klasor + "/sensor_sablonlari.csv");
    st << "sablon_id;parmak\n";
    for (auto& kv : sensor.sablonlar()) st << kv.first << ";" << kv.second << "\n";
    std::ofstream ol(klasor + "/olaylar.csv");
    ol << "no;tur;ders;numara;ad_soyad;durum;ayrinti\n";
    for (auto& o : c.olaylar())
        ol << o.no << ";" << o.tur << ";" << o.ders << ";" << o.numara << ";" << o.ad_soyad << ";" << o.durum << ";"
           << o.ayrinti << "\n";
}

// ---------------- Adım 3-4: tanıma deneyi ----------------
// BLM4021'in 30 öğrencisi Kayıt Modu ile (gürültüsüz) kaydedilir; sonra 40 sentetik öğrencinin her biri
// bekleme modunda 'tekrar' kez okutulur (31–40 kayıtsız). Gürültü: kötü görüntü, yanlış red, yanlış kabul.
// Her okutma için: sonuç, bulunan öğrenci, ekranda görünen mesaj, LED/bip ve parmak→ekran gecikmesi.
static const char* renkAdi(Renk r) {
    switch (r) { case Renk::YESIL: return "YESIL"; case Renk::KIRMIZI: return "KIRMIZI"; case Renk::SARI: return "SARI";
                 case Renk::MAVI: return "MAVI"; case Renk::SONUK_MAVI: return "SONUK_MAVI"; default: return "KAPALI"; }
}
static const char* bipAdi(BipDesen b) {
    switch (b) { case BipDesen::KISA: return "KISA"; case BipDesen::IKI_KISA: return "IKI_KISA";
                 case BipDesen::ALARM: return "ALARM"; default: return "SESSIZ"; }
}
static void deneyTanima(const std::string& veri, int tekrar, double kotu, double frr, double far_, uint32_t tohum) {
    SahteSensor sensor(162, tohum);
    BellekDepo depo;
    SahteGeriBildirim gb;
    Cihaz c(sensor, gb, depo);
    Rastgele r(tohum * 13 + 1);
    uint32_t ms = 0;
    const int64_t simdi = 1796389200;
    c.baslat(ms, simdi);
    auto liste = sentetikOku(veri);
    // Bir döngü turu: sensör komutlarının sanal süresi kadar zaman geçer; ekran, komutlar bittikten sonra güncellenir
    auto adim = [&]() {
        uint32_t once = sensor.sanalSureMs();
        size_t ekran_once = gb.gecmis.size();
        c.adim(ms, simdi);
        ms += 10 + (sensor.sanalSureMs() - once);
        for (size_t k = ekran_once; k < gb.gecmis.size(); k++) gb.gecmis[k].ms = ms;
    };
    auto bekle = [&](uint32_t sure) { uint32_t son = ms + sure; while (ms < son) adim(); };
    // 1) Kayıt (gürültüsüz)
    dersYukle(c, liste, "BLM4021", "Gömülü Sistemler", ms, simdi);
    c.komut("{\"komut\":\"kayit_baslat\",\"ders\":\"BLM4021\"}", ms, simdi);
    while (c.kayit().aktif()) {
        int p = parmakNo(c.kayit().durum().ogrenci.numara);
        sensor.parmakKoy(p); bekle(600); sensor.parmakKaldir(); bekle(400);
    }
    c.komut("{\"komut\":\"kayit_bitir\"}", ms, simdi);
    // 2) Tanıma okutmaları (rastgele sırayla)
    sensor.kotuGoruntuOrani(kotu);
    sensor.yanlisRedOrani(frr);
    sensor.yanlisKabulOrani(far_);
    std::vector<int> sira;
    for (int t = 0; t < tekrar; t++) for (int i = 0; i < (int)liste.size(); i++) sira.push_back(i);
    for (size_t i = sira.size(); i > 1; i--) std::swap(sira[i - 1], sira[r.aralik((uint32_t)i)]);
    std::printf("okutulan,kayitli,sonuc,bulunan,sablon,skor,ekran1,ekran2,ekran3,renk,led,bip,gecikme_ms\n");
    for (int idx : sira) {
        const auto& o = liste[idx];
        bool kayitli = c.veri().numaraninSablonu(o.numara) > 0;
        long once_olay = c.sonOlayNo();
        size_t once_ekran = gb.gecmis.size();
        uint32_t t0 = ms;
        sensor.parmakKoy(parmakNo(o.numara));
        uint32_t tut = 600 + r.aralik(600);
        bekle(tut);
        sensor.parmakKaldir();
        bekle(500);
        // ilk sonuç mesajı (tanıma ya da kötü görüntü)
        const Mesaj* m = nullptr; uint32_t m_ms = 0;
        for (size_t k = once_ekran; k < gb.gecmis.size(); k++)
            if (gb.gecmis[k].m.sure_ms > 0) { m = &gb.gecmis[k].m; m_ms = gb.gecmis[k].ms; break; }
        std::string sonuc = "OKUNAMADI", bulunan, sablon, skor;
        for (auto& ol : c.olaylar())
            if (ol.no > once_olay && ol.tur == "TANIMA") {
                sonuc = ol.durum; bulunan = ol.numara;
                size_t a = ol.ayrinti.find("sablon "), b = ol.ayrinti.find(" skor ");
                if (a != std::string::npos) { sablon = ol.ayrinti.substr(7, b - 7); skor = ol.ayrinti.substr(b + 6); }
                break;
            }
        std::printf("%s,%d,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%ld\n", o.numara.c_str(), kayitli ? 1 : 0, sonuc.c_str(),
                    bulunan.c_str(), sablon.c_str(), skor.c_str(), m ? m->satir[0].c_str() : "",
                    m ? m->satir[1].c_str() : "", m ? m->satir[2].c_str() : "", m ? renkAdi(m->renk) : "",
                    m ? (m->led == LedDesen::YANIP_SONME ? "YANIP_SONME" : "SABIT") : "", m ? bipAdi(m->bip) : "",
                    m ? (long)(m_ms - t0) : -1L);
    }
}

// ---------------- Adım 4: LED/buzzer desen çizelgesi ----------------
static void deneyDesen() {
    std::printf("mesaj,t_ms,r,g,b,buzzer\n");
    TanimaSonucu ok; ok.kod = TanimaKod::TANINDI; ok.ogrenci = {3, "99011003", "Mehmet", "Kaya"};
    TanimaSonucu yok; yok.kod = TanimaKod::TANINMADI;
    struct { const char* ad; Mesaj m; } liste[] = {
        {"Eşleşme var", tanimaMesaji(ok, "13:05")},
        {"Eşleşme yok", tanimaMesaji(yok, "13:05")},
        {"Görüntü alınamadı", mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::IKI_KISA, 1500, "Görüntü alınamadı")},
        {"Bekleme", mesajYap(Renk::SONUK_MAVI, LedDesen::SABIT, BipDesen::SESSIZ, 0, "HAZIR")},
    };
    for (auto& x : liste)
        for (uint32_t t = 0; t <= 3000; t += 10) {
            // mesaj süresi bitince cihaz bekleme ekranına döner
            bool bitti = x.m.sure_ms && t >= x.m.sure_ms;
            CikisDurumu c = bitti ? desenDurumu(liste[3].m, t - x.m.sure_ms) : desenDurumu(x.m, t);
            std::printf("%s,%u,%u,%u,%u,%d\n", x.ad, t, c.r, c.g, c.b, c.buzzer ? 1 : 0);
        }
}

// ---------------- Adım 5: ders yoklama deneyi ----------------
// İki ders kaydedilir; BLM4021 için N haftalık oturum. Her oturumda öğrencilerin geliş zamanı rastgele:
// %65 zamanında (−8..15 dk), %20 geç (15..30), %5 çok geç (30..40: giriş kapalı, 35'ten sonra yalnız çıkış), %10 gelmez.
// Ek: 3 öğrenci iki kez okutur, 2 başka ders öğrencisi ve 1 kayıtsız parmak denenir.
// Dosyalar: <klasor>/cihaz (cihaz dosyaları), plan.csv, olaylar.csv, canli.csv (30 sn'de bir tablo sayaçları)
static void deneyYoklama(const std::string& veri, const std::string& klasor, int oturum_sayisi, uint32_t tohum) {
    SahteSensor sensor(162, tohum);
    DiskDepo depo(klasor + "/cihaz");
    SahteGeriBildirim gb;
    Cihaz c(sensor, gb, depo);
    Rastgele r(tohum * 17 + 3);
    uint32_t ms = 0;
    int64_t simdi = epochYap({2026, 11, 30, 9, 0, 0});
    c.baslat(ms, simdi);
    c.saatAyarlayici([&](int64_t e) { simdi = e; });
    auto ilerle = [&](int64_t sn) { for (int64_t i = 0; i < sn * 10; i++) { ms += 100; if (i % 10 == 9) simdi++; c.adim(ms, simdi); } };
    auto okut = [&](int parmak) { sensor.parmakKoy(parmak); ilerle(1); sensor.parmakKaldir(); ilerle(1); };
    auto liste = sentetikOku(veri);
    // kayıt (gürültüsüz)
    const char* dersler[][2] = {{"BLM4021", "Gömülü Sistemler"}, {"BLM3011", "Mikroişlemciler"}};
    for (auto& d : dersler) {
        dersYukle(c, liste, d[0], d[1], ms, simdi);
        c.komut(std::string("{\"komut\":\"kayit_baslat\",\"ders\":\"") + d[0] + "\"}", ms, simdi);
        while (c.kayit().aktif()) okut(parmakNo(c.kayit().durum().ogrenci.numara));
        c.komut("{\"komut\":\"kayit_bitir\"}", ms, simdi);
    }
    std::vector<std::string> ders_ogr, dis_ogr;
    for (auto& o : liste) {
        bool d1 = false;
        for (auto& k : o.dersler) d1 |= k == "BLM4021";
        (d1 ? ders_ogr : dis_ogr).push_back(o.numara);
    }
    std::ofstream plan(klasor + "/plan.csv"), olay(klasor + "/olaylar.csv"), canli(klasor + "/canli.csv");
    plan << "oturum;numara;plan_sn;tur\n";
    olay << "oturum;no;gecen_sn;tur;numara;durum\n";
    canli << "oturum;gecen_sn;geldi;gec_geldi;bekleniyor;cikan;mod\n";
    for (int k = 0; k < oturum_sayisi; k++) {
        const int64_t bas = epochYap({2026, 12, 1, 13, 0, 0}) + (int64_t)k * 7 * 86400;
        simdi = bas - 10 * 60;
        c.komut("{\"komut\":\"yoklama_baslat\",\"ders\":\"BLM4021\",\"baslangic\":\"" +
                    tarihSaatMetni(bas).substr(0, 16) + "\"}", ms, simdi);
        // plan: (zaman, parmak, numara, tür)
        struct Gelis { int64_t sn; int parmak; std::string numara, tur; };
        std::vector<Gelis> g;
        for (auto& n : ders_ogr) {
            double x = r.ondalik();
            if (x < 0.65) g.push_back({-8 * 60 + (int64_t)r.aralik(23 * 60), parmakNo(n), n, "zamaninda"});
            else if (x < 0.85) g.push_back({15 * 60 + (int64_t)r.aralik(15 * 60), parmakNo(n), n, "gec"});
            else if (x < 0.90) g.push_back({30 * 60 + 5 + (int64_t)r.aralik(10 * 60), parmakNo(n), n, "cok_gec"});
            else plan << k + 1 << ";" << n << ";;gelmedi\n";
        }
        size_t normal = g.size();
        // Çıkış (50 dk'lık ders: 35–60. dk): %75 pencerede okutur, %10 erken dener (kabul edilmez), %15 okutmaz
        for (size_t i = 0; i < normal; i++) {
            if (g[i].tur == "cok_gec") continue;
            double x = r.ondalik();
            if (x < 0.75) g.push_back({36 * 60 + (int64_t)r.aralik(22 * 60), g[i].parmak, g[i].numara, "cikis"});
            else if (x < 0.85) g.push_back({31 * 60 + (int64_t)r.aralik(2 * 60), g[i].parmak, g[i].numara, "cikis_erken"});
        }
        for (int i = 0; i < 3 && i < (int)normal; i++) {   // iki kez okutanlar
            Gelis t = g[r.aralik((uint32_t)normal)];
            if (t.tur == "cok_gec") continue;
            t.sn += 60 + r.aralik(120); t.tur = "tekrar";
            g.push_back(t);
        }
        for (int i = 0; i < 2; i++) {
            const std::string& n = dis_ogr[r.aralik((uint32_t)dis_ogr.size())];
            g.push_back({(int64_t)r.aralik(20 * 60), parmakNo(n), n, "baska_ders"});
        }
        g.push_back({(int64_t)r.aralik(20 * 60), 99999, "", "kayitsiz"});
        std::sort(g.begin(), g.end(), [](const Gelis& a, const Gelis& b) { return a.sn < b.sn; });
        for (auto& x : g) plan << k + 1 << ";" << x.numara << ";" << x.sn << ";" << x.tur << "\n";
        long son_olay = c.sonOlayNo();
        size_t i = 0;
        int64_t son_canli = -100000;
        while (simdi < bas + 62 * 60) {
            int64_t gecen = simdi - bas;
            if (gecen - son_canli >= 30) {
                son_canli = gecen;
                auto& y = c.yoklama();
                canli << k + 1 << ";" << gecen << ";" << y.sayi(YoklamaDurumu::GELDI) << ";"
                      << y.sayi(YoklamaDurumu::GEC_GELDI) << ";" << y.sayi(YoklamaDurumu::BEKLENIYOR) << ";"
                      << y.cikanSayisi() << ";"
                      << modAdi(c.mod()) << "\n";
            }
            if (i < g.size() && gecen >= g[i].sn) okut(g[i++].parmak);
            else ilerle(1);
        }
        if (c.mod() == Mod::DERS) c.komut("{\"komut\":\"oturum_bitir\"}", ms, simdi);
        for (auto& o : c.olaylar())
            if (o.no > son_olay && (o.tur == "YOKLAMA" || o.tur == "TANIMA" || o.durum == "YOKLAMA_KAPANDI" ||
                                    o.durum == "GIRIS_KAPANDI"))
                olay << k + 1 << ";" << o.no << ";" << (o.zaman - bas) << ";" << o.tur << ";" << o.numara << ";"
                     << o.durum << "\n";
        std::printf("oturum %d: %s geldi=%d gec=%d gelmedi=%d\n", k + 1, c.yoklama().dosya().c_str(),
                    c.yoklama().sayi(YoklamaDurumu::GELDI), c.yoklama().sayi(YoklamaDurumu::GEC_GELDI),
                    c.yoklama().sayi(YoklamaDurumu::GELMEDI));
    }
}

// ---------------- DonanımV1: erken bitirme + yalnız çıkış deneyi ----------------
// N oturum; her oturumda ders süresi (50/60/90/110), erken bitirme denemesinin anı ve okutmalar rastgeledir.
// Öğrencilerin %25'i girişte okutmaz; herkes sonradan 0–2 kez daha okutur (giriş kapalı / çıkış / pencere dışı).
// Dosyalar: <klasor>/oturumlar.csv, okutmalar.csv (karar anı ve sonucu), sonuc.csv (kapanıştaki tablo), cihaz/
static void deneyErken(const std::string& veri, const std::string& klasor, int oturum_sayisi, uint32_t tohum) {
    SahteSensor sensor(162, tohum);
    DiskDepo depo(klasor + "/cihaz");
    SahteGeriBildirim gb;
    Cihaz c(sensor, gb, depo);
    Rastgele r(tohum * 31 + 7);
    uint32_t ms = 0;
    int64_t simdi = epochYap({2026, 11, 30, 9, 0, 0});
    c.baslat(ms, simdi);
    auto ilerle = [&](int64_t sn) { for (int64_t i = 0; i < sn * 10; i++) { ms += 100; if (i % 10 == 9) simdi++; c.adim(ms, simdi); } };
    auto okut = [&](int parmak) { sensor.parmakKoy(parmak); ilerle(1); sensor.parmakKaldir(); ilerle(1); };
    dersYukle(c, sentetikOku(veri), "BLM4021", "Gömülü Sistemler", ms, simdi);
    c.komut("{\"komut\":\"kayit_baslat\",\"ders\":\"BLM4021\"}", ms, simdi);
    while (c.kayit().aktif()) okut(parmakNo(c.kayit().durum().ogrenci.numara));
    c.komut("{\"komut\":\"kayit_bitir\"}", ms, simdi);

    std::ofstream ot(klasor + "/oturumlar.csv"), ok(klasor + "/okutmalar.csv"), so(klasor + "/sonuc.csv");
    ot << "oturum;sure_dk;deneme_sn;kabul;bitis_sn;kapanis_sn\n";
    ok << "oturum;gecen_sn;numara;durum\n";
    so << "oturum;numara;durum;giris_sn;cikis_sn;devamsizlik\n";
    const int sureler[] = {50, 60, 90, 110};
    for (int k = 0; k < oturum_sayisi; k++) {
        const int64_t bas = epochYap({2026, 12, 1, 13, 0, 0}) + (int64_t)k * 86400;
        const int sure = sureler[r.aralik(4)];
        // Erken bitirme denemesi: %20 30. dk'dan önce (ret), %15 planlanan bitişten sonra (ret), %65 arada (kabul)
        const double x = r.ondalik();
        const int64_t deneme = x < 0.20 ? 5 * 60 + (int64_t)r.aralik(25 * 60 - 10)
                               : x < 0.35 ? sure * 60 + (int64_t)r.aralik(9 * 60)
                                          : 30 * 60 + (int64_t)r.aralik((uint32_t)(sure - 31) * 60);
        simdi = bas - 10 * 60;
        c.komut("{\"komut\":\"yoklama_baslat\",\"ders\":\"BLM4021\",\"baslangic\":\"" +
                    tarihSaatMetni(bas).substr(0, 16) + "\",\"sure_dk\":" + std::to_string(sure) + "}", ms, simdi);
        std::vector<std::pair<int64_t, std::string>> g;
        for (auto& s : c.yoklama().tablo()) {
            const std::string& n = s.ogrenci.numara;
            if (r.ondalik() < 0.75) g.push_back({-8 * 60 + (int64_t)r.aralik(38 * 60), n});
            for (uint32_t i = r.aralik(3); i > 0; i--) g.push_back({28 * 60 + (int64_t)r.aralik((uint32_t)(sure - 17) * 60), n});
        }
        std::sort(g.begin(), g.end());
        bool denendi = false, kabul = false;
        size_t i = 0;
        long son = c.sonOlayNo();
        int64_t kapandi = 0;
        while (c.mod() == Mod::DERS) {
            int64_t gecen = simdi - bas;
            if (!denendi && gecen >= deneme) {
                denendi = true;
                kabul = c.komut("{\"komut\":\"ders_erken_bitir\"}", ms, simdi).find("true") != std::string::npos;
                ot << k + 1 << ";" << sure << ";" << gecen << ";" << kabul << ";";
            } else if (i < g.size() && gecen >= g[i].first) {
                okut(parmakNo(g[i++].second));
            } else {
                ilerle(1);
            }
            for (auto& o : c.olaylar()) {
                if (o.no <= son) continue;
                son = o.no;
                if (o.tur == "YOKLAMA") ok << k + 1 << ";" << (o.zaman - bas) << ";" << o.numara << ";" << o.durum << "\n";
                if (o.durum == "YOKLAMA_KAPANDI") kapandi = o.zaman - bas;
            }
        }
        ot << (c.yoklama().bitis() - bas) << ";" << kapandi << "\n";
        for (auto& s : c.yoklama().tablo())
            so << k + 1 << ";" << s.ogrenci.numara << ";" << yoklamaDurumKodu(s.durum) << ";"
               << (s.zaman ? std::to_string(s.zaman - bas) : "") << ";" << (s.cikis ? std::to_string(s.cikis - bas) : "")
               << ";" << devamsizlikDegeri(s.durum, s.cikis != 0) << "\n";
    }
}

// ---------------- Adım 6a: oturma algoritması deneyi ----------------
// satir×sutun salon, 'ogrenci' kişi, 'sinav' ardışık sınav, 'tohum_sayisi' tekrar. Her sınavda geliş sırası rastgele.
// Algoritma (koltukSec) ile kuralsız rastgele yerleşim (karşılaştırma) aynı geliş sırasıyla çalışır; her biri
// kendi geçmişini biriktirir. ozet.csv: her tohum/sınav için çakışma sayıları; yerlesim.csv: ilk tohumun tüm düzenleri.
static void deneyOturma(const std::string& klasor, int satir, int sutun, int ogrenci, int sinav, int tohum_sayisi) {
    Salon s{satir, sutun};
    std::ofstream oz(klasor + "/ozet.csv"), yer(klasor + "/yerlesim.csv");
    oz << "tohum;sinav;algoritma_cakisma;rastgele_cakisma;zorunlu_ogrenci;gecmis_cift;plan_cakisma;plan_adim;plan_ms\n";
    yer << "yontem;sinav;sira;koltuk;koltuk_adi;numara\n";
    for (int t = 1; t <= tohum_sayisi; t++) {
        Rastgele r(t * 1000 + satir * 31 + sutun * 7 + ogrenci);
        Gecmis g_alg, g_rnd, g_plan;
        for (int e = 1; e <= sinav; e++) {
            std::vector<std::string> sira;
            for (int i = 1; i <= ogrenci; i++) sira.push_back(std::to_string(99011000 + i));
            for (int i = ogrenci - 1; i > 0; i--) std::swap(sira[i], sira[r.aralik(i + 1)]);
            Yerlesim ya(s.koltukSayisi()), yr(s.koltukSayisi());
            int zorunlu = 0, adim = 0;
            for (auto& n : sira) {
                int c = 0;
                int k = koltukSec(ya, s, n, g_alg, r, &c);
                ya[k] = n;
                zorunlu += c > 0;
                // karşılaştırma: kuralsız rastgele boş koltuk
                std::vector<int> bos;
                for (int j = 0; j < s.koltukSayisi(); j++) if (yr[j].empty()) bos.push_back(j);
                int kr = bos[r.aralik((uint32_t)bos.size())];
                yr[kr] = n;
                adim++;
                if (t == 1) {
                    yer << "algoritma;" << e << ";" << adim << ";" << k << ";" << koltukAdi(k, s) << ";" << n << "\n";
                    yer << "rastgele;" << e << ";" << adim << ";" << kr << ";" << koltukAdi(kr, s) << ";" << n << "\n";
                }
            }
            // plan yöntemi (cihazın kullandığı): sınav başında herkes için plan, okutunca plandaki koltuk
            int plan_adim = 0;
            auto t0 = std::chrono::steady_clock::now();
            Yerlesim yp = planOlustur(sira, s, g_plan, r, 3000, &plan_adim);   // cihazdaki sınır
            double plan_ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
            if (t == 1)
                for (int k = 0; k < s.koltukSayisi(); k++)
                    if (!yp[k].empty()) yer << "plan;" << e << ";0;" << k << ";" << koltukAdi(k, s) << ";" << yp[k] << "\n";
            oz << t << ";" << e << ";" << toplamCakisma(ya, s, g_alg) << ";" << toplamCakisma(yr, s, g_rnd) << ";"
               << zorunlu << ";" << g_alg.size() << ";" << toplamCakisma(yp, s, g_plan) << ";" << plan_adim << ";"
               << plan_ms << "\n";
            for (auto& c : komsuCiftleri(ya, s)) g_alg.insert(c);
            for (auto& c : komsuCiftleri(yr, s)) g_rnd.insert(c);
            for (auto& c : komsuCiftleri(yp, s)) g_plan.insert(c);
        }
    }
}

// ---------------- Adım 6b: sınav modu deneyi ----------------
// BLM4021 (30 öğrenci) için 'sinav_sayisi' ardışık sınav, satir×sutun salon. Geliş: %85 pencere içinde (−15..+5),
// %5 erken (açılmadan önce dener, sonra pencere içinde tekrar gelir), %5 geç (+5 sonrası), %5 gelmez;
// ayrıca 3 tekrar okutma, 1 başka ders öğrencisi, 1 kayıtsız parmak. Dosyalar <klasor>/cihaz; olaylar.csv, plan.csv
static void deneySinav(const std::string& veri, const std::string& klasor, int sinav_sayisi, int satir, int sutun,
                       uint32_t tohum) {
    SahteSensor sensor(162, tohum);
    DiskDepo depo(klasor + "/cihaz");
    SahteGeriBildirim gb;
    Cihaz c(sensor, gb, depo);
    Rastgele r(tohum * 29 + 5);
    c.tohumKaynagi([&]() { return r.sonraki(); });
    uint32_t ms = 0;
    int64_t simdi = epochYap({2026, 11, 30, 9, 0, 0});
    c.baslat(ms, simdi);
    auto ilerle = [&](int64_t sn) { for (int64_t i = 0; i < sn * 10; i++) { ms += 100; if (i % 10 == 9) simdi++; c.adim(ms, simdi); } };
    auto okut = [&](int parmak) { sensor.parmakKoy(parmak); ilerle(1); sensor.parmakKaldir(); ilerle(1); };
    auto liste = sentetikOku(veri);
    const char* dersler[][2] = {{"BLM4021", "Gömülü Sistemler"}, {"BLM3011", "Mikroişlemciler"}};
    for (auto& d : dersler) {
        dersYukle(c, liste, d[0], d[1], ms, simdi);
        c.komut(std::string("{\"komut\":\"kayit_baslat\",\"ders\":\"") + d[0] + "\"}", ms, simdi);
        while (c.kayit().aktif()) okut(parmakNo(c.kayit().durum().ogrenci.numara));
        c.komut("{\"komut\":\"kayit_bitir\"}", ms, simdi);
    }
    std::vector<std::string> ders_ogr, dis_ogr;
    for (auto& o : liste) {
        bool d1 = false;
        for (auto& k : o.dersler) d1 |= k == "BLM4021";
        (d1 ? ders_ogr : dis_ogr).push_back(o.numara);
    }
    std::ofstream plan(klasor + "/plan.csv"), olay(klasor + "/olaylar.csv");
    plan << "sinav;numara;plan_sn;tur\n";
    olay << "sinav;no;gecen_sn;tur;numara;durum;koltuk\n";
    for (int e = 1; e <= sinav_sayisi; e++) {
        const int64_t bas = epochYap({2026, 12, 2, 10, 0, 0}) + (int64_t)(e - 1) * 14 * 86400;
        simdi = bas - 30 * 60;
        std::string cevap = c.komut("{\"komut\":\"sinav_baslat\",\"ders\":\"BLM4021\",\"baslangic\":\"" +
                                    tarihSaatMetni(bas).substr(0, 16) + "\",\"satir\":" + std::to_string(satir) +
                                    ",\"sutun\":" + std::to_string(sutun) + "}", ms, simdi);
        struct Gelis { int64_t sn; int parmak; std::string numara, tur; };
        std::vector<Gelis> g;
        for (auto& n : ders_ogr) {
            double x = r.ondalik();
            if (x < 0.85) g.push_back({-15 * 60 + 5 + (int64_t)r.aralik(19 * 60), parmakNo(n), n, "pencerede"});
            else if (x < 0.90) {
                g.push_back({-25 * 60 + (int64_t)r.aralik(9 * 60), parmakNo(n), n, "erken"});
                g.push_back({-10 * 60 + (int64_t)r.aralik(10 * 60), parmakNo(n), n, "erken_tekrar"});
            } else if (x < 0.95) g.push_back({5 * 60 + 10 + (int64_t)r.aralik(5 * 60), parmakNo(n), n, "gec"});
            else plan << e << ";" << n << ";;gelmedi\n";
        }
        size_t normal = g.size();
        for (int i = 0; i < 3; i++) {
            Gelis t = g[r.aralik((uint32_t)normal)];
            if (t.tur != "pencerede") continue;
            t.sn += 30 + r.aralik(60); t.tur = "tekrar";
            g.push_back(t);
        }
        g.push_back({-10 * 60 + (int64_t)r.aralik(600), parmakNo(dis_ogr[r.aralik((uint32_t)dis_ogr.size())]), "", "baska_ders"});
        g.push_back({-10 * 60 + (int64_t)r.aralik(600), 99999, "", "kayitsiz"});
        std::sort(g.begin(), g.end(), [](const Gelis& a, const Gelis& b) { return a.sn < b.sn; });
        for (auto& x : g) plan << e << ";" << x.numara << ";" << x.sn << ";" << x.tur << "\n";
        long son_olay = c.sonOlayNo();
        size_t i = 0;
        while (simdi < bas + 12 * 60) {
            if (i < g.size() && simdi - bas >= g[i].sn) okut(g[i++].parmak);
            else ilerle(1);
        }
        for (auto& o : c.olaylar())
            if (o.no > son_olay && (o.tur == "SINAV" || o.tur == "TANIMA" || o.durum == "SINAV_KAPANDI"))
                olay << e << ";" << o.no << ";" << (o.zaman - bas) << ";" << o.tur << ";" << o.numara << ";" << o.durum
                     << ";" << o.koltuk << "\n";
        std::printf("sinav %d: %s | girdi=%d gelmedi=%d plan_cakisma=%d plan_adim=%d\n", e, cevap.c_str(),
                    c.sinav().sayi(SinavDurumu::GIRDI), c.sinav().sayi(SinavDurumu::GELMEDI), c.sinav().planCakismasi(),
                    c.sinav().planAdimi());
    }
}

int deneyCalistir(int argc, char** argv) {
    if (argc < 3) { std::fprintf(stderr, "kullanim: program deney <okuma|cizelge> ...\n"); return 2; }
    std::string ad = argv[2];
    if (ad == "okuma") { deneyOkuma(argc > 3 ? std::atoi(argv[3]) : 500); return 0; }
    if (ad == "cizelge") { deneyCizelge(); return 0; }
    if (ad == "desen") { deneyDesen(); return 0; }
    if (ad == "tanima" && argc >= 4)
    {   // program deney tanima <veri> [tekrar] [kotu] [frr] [far] [tohum]
        deneyTanima(argv[3], argc > 4 ? std::atoi(argv[4]) : 5, argc > 5 ? std::atof(argv[5]) : 0,
                    argc > 6 ? std::atof(argv[6]) : 0, argc > 7 ? std::atof(argv[7]) : 0,
                    argc > 8 ? std::atoi(argv[8]) : 42);
        return 0;
    }
    if (ad == "erken" && argc >= 5) {
        deneyErken(argv[3], argv[4], argc > 5 ? std::atoi(argv[5]) : 40, argc > 6 ? std::atoi(argv[6]) : 42);
        return 0;
    }
    if (ad == "yoklama" && argc >= 5) {
        deneyYoklama(argv[3], argv[4], argc > 5 ? std::atoi(argv[5]) : 5, argc > 6 ? std::atoi(argv[6]) : 42);
        return 0;
    }
    if (ad == "oturma" && argc >= 9) {   // program deney oturma <klasor> <satir> <sutun> <ogrenci> <sinav> <tohum_sayisi>
        deneyOturma(argv[3], std::atoi(argv[4]), std::atoi(argv[5]), std::atoi(argv[6]), std::atoi(argv[7]),
                    std::atoi(argv[8]));
        return 0;
    }
    if (ad == "sinav" && argc >= 5) {   // program deney sinav <veri> <klasor> [sinav] [satir] [sutun] [tohum]
        deneySinav(argv[3], argv[4], argc > 5 ? std::atoi(argv[5]) : 3, argc > 6 ? std::atoi(argv[6]) : 5,
                   argc > 7 ? std::atoi(argv[7]) : 7, argc > 8 ? std::atoi(argv[8]) : 42);
        return 0;
    }
    if (ad == "kayit" && argc >= 5) { deneyKayit(argv[3], argv[4], argc > 5 ? std::atoi(argv[5]) : 42); return 0; }
    std::fprintf(stderr, "bilinmeyen deney: %s\n", ad.c_str());
    return 2;
}
