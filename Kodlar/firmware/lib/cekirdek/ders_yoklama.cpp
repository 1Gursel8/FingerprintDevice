// ders_yoklama.cpp — ders yoklaması kuralları, tablo dosyası ve devamsızlık toplamları.
#include "ders_yoklama.h"
#include <cstdio>
#include <cstdlib>
#include "csv.h"
#include "zaman.h"

namespace cekirdek {

static const char* YOKLAMA_BASLIK = "numara;ad;soyad;durum;saat;devamsizlik";
static const char* DEVAMSIZLIK_BASLIK = "numara;ad;soyad;toplam_devamsizlik;oturum;geldi;gec_geldi;gelmedi";

const char* yoklamaDurumKodu(YoklamaDurumu d) {
    switch (d) {
        case YoklamaDurumu::GELDI: return "GELDI";
        case YoklamaDurumu::GEC_GELDI: return "GEC_GELDI";
        case YoklamaDurumu::GELMEDI: return "GELMEDI";
        default: return "BEKLENIYOR";
    }
}

const char* yoklamaDurumMetni(YoklamaDurumu d) {
    switch (d) {
        case YoklamaDurumu::GELDI: return "GELDİ";
        case YoklamaDurumu::GEC_GELDI: return "GEÇ GELDİ";
        case YoklamaDurumu::GELMEDI: return "GELMEDİ";
        default: return "BEKLENİYOR";
    }
}

double devamsizlikDegeri(YoklamaDurumu d) {
    switch (d) {
        case YoklamaDurumu::GEC_GELDI: return 0.5;
        case YoklamaDurumu::GELMEDI: return 1.0;
        default: return 0.0;
    }
}

YoklamaDurumu yoklamaDurumCoz(const std::string& kod) {
    if (kod == "GELDI") return YoklamaDurumu::GELDI;
    if (kod == "GEC_GELDI") return YoklamaDurumu::GEC_GELDI;
    if (kod == "GELMEDI") return YoklamaDurumu::GELMEDI;
    return YoklamaDurumu::BEKLENIYOR;
}

YoklamaDurumu yoklamaKurali(int64_t gecen_sn) {
    if (gecen_sn < GELDI_SINIRI_DK * 60) return YoklamaDurumu::GELDI;   // başlangıçtan önce de GELDİ
    if (gecen_sn < GEC_SINIRI_DK * 60) return YoklamaDurumu::GEC_GELDI;
    return YoklamaDurumu::GELMEDI;                                      // giriş kapalı
}

static std::string devamsizlikMetni(double d) {
    char b[8];
    snprintf(b, sizeof b, d == (int)d ? "%.0f" : "%.1f", d);
    return b;
}

std::string DersYoklama::dosya() const { return "/" + ders_ + "/yoklama_" + dosyaDamgasi(baslangic_) + ".csv"; }

int DersYoklama::sayi(YoklamaDurumu d) const {
    int n = 0;
    for (auto& s : tablo_) n += s.durum == d;
    return n;
}

bool DersYoklama::baslat(const std::string& ders, int64_t baslangic) {
    Ders d;
    if (!veri_.dersBul(ders, d)) return false;
    ders_ = ders;
    baslangic_ = baslangic;
    tablo_.clear();
    for (auto& o : veri_.ogrenciler(ders)) tablo_.push_back({o, YoklamaDurumu::BEKLENIYOR, 0});
    acik_ = true;
    return tabloyuYaz();
}

bool DersYoklama::devamEt(const std::string& ders, int64_t baslangic) {
    // Önce mevcut dosyayı oku (baslat() tabloyu BEKLENIYOR olarak yeniden yazacağı için)
    std::string icerik;
    bool dosya_var = depo_.oku("/" + ders + "/yoklama_" + dosyaDamgasi(baslangic) + ".csv", icerik);
    if (!baslat(ders, baslangic)) return false;
    if (!dosya_var) return true;
    // dosyadaki durumları ve saatleri geri yükle
    auto satirlar = csvCoz(icerik);
    for (size_t i = 1; i < satirlar.size(); i++) {
        if (satirlar[i].size() < 5) continue;
        for (auto& s : tablo_)
            if (s.ogrenci.numara == satirlar[i][0]) {
                s.durum = yoklamaDurumCoz(satirlar[i][3]);
                int64_t e = 0;
                if (!satirlar[i][4].empty() &&
                    metindenEpoch(tarihSaatMetni(baslangic_).substr(0, 10) + " " + satirlar[i][4], e))
                    s.zaman = e;
            }
    }
    return tabloyuYaz();
}

OkutmaKarari DersYoklama::okutma(const std::string& numara, int64_t simdi, YoklamaSatiri& satir) {
    YoklamaSatiri* s = nullptr;
    for (auto& x : tablo_) if (x.ogrenci.numara == numara) s = &x;
    if (!s) return OkutmaKarari::DERSTE_YOK;
    satir = *s;
    if (s->durum == YoklamaDurumu::GELDI || s->durum == YoklamaDurumu::GEC_GELDI) return OkutmaKarari::ZATEN_VAR;
    if (simdi - baslangic_ < -YOKLAMA_ONCE_DK * 60) return OkutmaKarari::HENUZ_ACILMADI;
    YoklamaDurumu karar = yoklamaKurali(simdi - baslangic_);
    if (karar == YoklamaDurumu::GELMEDI) return OkutmaKarari::KAPALI;
    s->durum = karar;
    s->zaman = simdi;
    tabloyuYaz();   // önce dosya, sonra geri bildirim
    satir = *s;
    return karar == YoklamaDurumu::GELDI ? OkutmaKarari::GELDI : OkutmaKarari::GEC_GELDI;
}

void DersYoklama::kapat() {
    if (!acik_) return;
    for (auto& s : tablo_)
        if (s.durum == YoklamaDurumu::BEKLENIYOR) s.durum = YoklamaDurumu::GELMEDI;
    tabloyuYaz();
    devamsizlikGuncelle();
    acik_ = false;
}

bool DersYoklama::tabloyuYaz() {
    std::string icerik = std::string(YOKLAMA_BASLIK) + "\n";
    for (auto& s : tablo_) {
        std::string saat = s.zaman ? tarihSaatMetni(s.zaman).substr(11) : "";
        std::string dev = s.durum == YoklamaDurumu::BEKLENIYOR ? "" : devamsizlikMetni(devamsizlikDegeri(s.durum));
        icerik += alanlariBirlestir({s.ogrenci.numara, s.ogrenci.ad, s.ogrenci.soyad, yoklamaDurumKodu(s.durum), saat,
                                     dev}) + "\n";
    }
    return depo_.yaz(dosya(), icerik);
}

// /<DERS>/devamsizlik.csv: öğrenci başına dönem toplamı (her kapanışta bu oturumun sonucu eklenir)
void DersYoklama::devamsizlikGuncelle() {
    const std::string yol = "/" + ders_ + "/devamsizlik.csv";
    std::string icerik;
    std::vector<Satir> eski;
    if (depo_.oku(yol, icerik)) eski = csvCoz(icerik);
    std::vector<Satir> yeni{alanlaraBol(DEVAMSIZLIK_BASLIK)};
    for (auto& s : tablo_) {
        double toplam = 0;
        int oturum = 0, geldi = 0, gec = 0, gelmedi = 0;
        for (size_t i = 1; i < eski.size(); i++)
            if (eski[i].size() >= 8 && eski[i][0] == s.ogrenci.numara) {
                toplam = std::atof(eski[i][3].c_str());
                oturum = std::atoi(eski[i][4].c_str());
                geldi = std::atoi(eski[i][5].c_str());
                gec = std::atoi(eski[i][6].c_str());
                gelmedi = std::atoi(eski[i][7].c_str());
            }
        toplam += devamsizlikDegeri(s.durum);
        oturum++;
        geldi += s.durum == YoklamaDurumu::GELDI;
        gec += s.durum == YoklamaDurumu::GEC_GELDI;
        gelmedi += s.durum == YoklamaDurumu::GELMEDI;
        yeni.push_back({s.ogrenci.numara, s.ogrenci.ad, s.ogrenci.soyad, devamsizlikMetni(toplam),
                        std::to_string(oturum), std::to_string(geldi), std::to_string(gec), std::to_string(gelmedi)});
    }
    depo_.yaz(yol, csvYaz(yeni));
}

}  // namespace cekirdek
