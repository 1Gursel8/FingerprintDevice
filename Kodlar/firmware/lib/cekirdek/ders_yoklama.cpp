// ders_yoklama.cpp — ders yoklaması kuralları, tablo dosyası ve devamsızlık toplamları.
#include "ders_yoklama.h"
#include <cstdio>
#include <cstdlib>
#include "csv.h"
#include "zaman.h"

namespace cekirdek {

static const char* YOKLAMA_BASLIK = "numara;ad;soyad;durum;saat;devamsizlik;cikis_saati";
static const char* DEVAMSIZLIK_BASLIK = "numara;ad;soyad;toplam_devamsizlik;oturum;geldi;gec_geldi;gelmedi;cikis_yok;yalniz_cikis";

const char* yoklamaDurumKodu(YoklamaDurumu d) {
    switch (d) {
        case YoklamaDurumu::GELDI: return "GELDI";
        case YoklamaDurumu::GEC_GELDI: return "GEC_GELDI";
        case YoklamaDurumu::GELMEDI: return "GELMEDI";
        case YoklamaDurumu::YALNIZ_CIKIS: return "YALNIZ_CIKIS";
        default: return "BEKLENIYOR";
    }
}

const char* yoklamaDurumMetni(YoklamaDurumu d) {
    switch (d) {
        case YoklamaDurumu::GELDI: return "GELDİ";
        case YoklamaDurumu::GEC_GELDI: return "GEÇ GELDİ";
        case YoklamaDurumu::GELMEDI: return "GELMEDİ";
        case YoklamaDurumu::YALNIZ_CIKIS: return "YALNIZ ÇIKIŞ";
        default: return "BEKLENİYOR";
    }
}

double devamsizlikDegeri(YoklamaDurumu d, bool cikis) {
    switch (d) {
        case YoklamaDurumu::GELDI: return cikis ? 0.0 : 0.5;
        case YoklamaDurumu::GEC_GELDI: return cikis ? 0.5 : 1.0;
        case YoklamaDurumu::GELMEDI: return 1.0;
        case YoklamaDurumu::YALNIZ_CIKIS: return 0.5;
        default: return 0.0;
    }
}

YoklamaDurumu yoklamaDurumCoz(const std::string& kod) {
    if (kod == "GELDI") return YoklamaDurumu::GELDI;
    if (kod == "GEC_GELDI") return YoklamaDurumu::GEC_GELDI;
    if (kod == "GELMEDI") return YoklamaDurumu::GELMEDI;
    if (kod == "YALNIZ_CIKIS") return YoklamaDurumu::YALNIZ_CIKIS;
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

int DersYoklama::cikanSayisi() const {
    int n = 0;
    for (auto& s : tablo_) n += s.cikis != 0;
    return n;
}

bool DersYoklama::devamsizlikBelli(const YoklamaSatiri& s) const {
    return s.durum == YoklamaDurumu::GELMEDI || s.cikis != 0 || (!acik_ && s.durum != YoklamaDurumu::BEKLENIYOR);
}

// "SS:DD:ss" metnini oturumun gününe yerleştirir; ders gece yarısını geçtiyse ertesi güne kaydırır
static int64_t saattenEpoch(int64_t baslangic, const std::string& saat) {
    int64_t e = 0;
    if (saat.empty() || !metindenEpoch(tarihSaatMetni(baslangic).substr(0, 10) + " " + saat, e)) return 0;
    if (e < baslangic - YOKLAMA_ONCE_DK * 60) e += 86400;
    return e;
}

void DersYoklama::bitisAyarla(int64_t bitis) {
    bitis_ = bitis;
    cikis_acilis_ = bitis - CIKIS_ONCE_DK * 60;
    kapanis_ = bitis + CIKIS_SONRA_DK * 60;
}

bool DersYoklama::baslat(const std::string& ders, int64_t baslangic, int sure_dk) {
    Ders d;
    if (!veri_.dersBul(ders, d)) return false;
    ders_ = ders;
    baslangic_ = baslangic;
    bitisAyarla(baslangic + (int64_t)sure_dk * 60);
    giris_kapandi_ = false;
    tablo_.clear();
    for (auto& o : veri_.ogrenciler(ders)) tablo_.push_back({o, YoklamaDurumu::BEKLENIYOR, 0, 0});
    acik_ = true;
    return tabloyuYaz();
}

bool DersYoklama::devamEt(const std::string& ders, int64_t baslangic, int64_t bitis, int64_t cikis_acilis,
                          int64_t kapanis) {
    // Önce mevcut dosyayı oku (baslat() tabloyu BEKLENIYOR olarak yeniden yazacağı için)
    std::string icerik;
    bool dosya_var = depo_.oku("/" + ders + "/yoklama_" + dosyaDamgasi(baslangic) + ".csv", icerik);
    if (!baslat(ders, baslangic)) return false;
    if (bitis > baslangic) bitisAyarla(bitis);
    if (cikis_acilis > baslangic && kapanis > cikis_acilis) {
        cikis_acilis_ = cikis_acilis;
        kapanis_ = kapanis;
    }
    if (!dosya_var) return true;
    // dosyadaki durumları ve saatleri geri yükle
    auto satirlar = csvCoz(icerik);
    for (size_t i = 1; i < satirlar.size(); i++) {
        if (satirlar[i].size() < 5) continue;
        for (auto& s : tablo_)
            if (s.ogrenci.numara == satirlar[i][0]) {
                s.durum = yoklamaDurumCoz(satirlar[i][3]);
                s.zaman = saattenEpoch(baslangic_, satirlar[i][4]);
                if (satirlar[i].size() >= 7) s.cikis = saattenEpoch(baslangic_, satirlar[i][6]);
            }
    }
    return tabloyuYaz();
}

OkutmaKarari DersYoklama::okutma(const std::string& numara, int64_t simdi, YoklamaSatiri& satir) {
    YoklamaSatiri* s = nullptr;
    for (auto& x : tablo_) if (x.ogrenci.numara == numara) s = &x;
    if (!s) return OkutmaKarari::DERSTE_YOK;
    satir = *s;
    if (s->cikis) return OkutmaKarari::ZATEN_CIKTI;
    if (s->durum == YoklamaDurumu::GELDI || s->durum == YoklamaDurumu::GEC_GELDI) {
        // Girişi var: ikinci okutma çıkış penceresindeyse çıkıştır
        if (!cikisAcik(simdi)) return OkutmaKarari::ZATEN_VAR;
        s->cikis = simdi;
        tabloyuYaz();   // önce dosya, sonra geri bildirim
        satir = *s;
        return OkutmaKarari::CIKIS_ALINDI;
    }
    if (simdi - baslangic_ < -YOKLAMA_ONCE_DK * 60) return OkutmaKarari::HENUZ_ACILMADI;
    YoklamaDurumu karar = yoklamaKurali(simdi - baslangic_);
    if (karar == YoklamaDurumu::GELMEDI) {
        // Giriş kapalı ve girişi yok: çıkış penceresindeyse yalnız çıkışı yazılır (0,5 devamsızlık)
        if (!cikisAcik(simdi)) return OkutmaKarari::KAPALI;
        s->durum = YoklamaDurumu::YALNIZ_CIKIS;
        s->cikis = simdi;
        tabloyuYaz();
        satir = *s;
        return OkutmaKarari::YALNIZ_CIKIS;
    }
    s->durum = karar;
    s->zaman = simdi;
    tabloyuYaz();   // önce dosya, sonra geri bildirim
    satir = *s;
    return karar == YoklamaDurumu::GELDI ? OkutmaKarari::GELDI : OkutmaKarari::GEC_GELDI;
}

bool DersYoklama::girisiKapat(int64_t simdi) {
    if (!acik_ || giris_kapandi_ || simdi - baslangic_ < GEC_SINIRI_DK * 60) return false;
    giris_kapandi_ = true;
    for (auto& s : tablo_)
        if (s.durum == YoklamaDurumu::BEKLENIYOR) s.durum = YoklamaDurumu::GELMEDI;
    tabloyuYaz();
    return true;
}

ErkenBitirme DersYoklama::erkenBitir(int64_t simdi) {
    if (simdi >= bitis_) return ErkenBitirme::ZATEN_BITTI;
    if (simdi - baslangic_ < ERKEN_BITIRME_DK * 60) return ErkenBitirme::SURE_DOLMADI;
    bitis_ = simdi;
    if (simdi < cikis_acilis_) cikis_acilis_ = simdi;   // planlanan pencere zaten açıldıysa açılışı değişmez
    kapanis_ = simdi + ERKEN_CIKIS_DK * 60;
    return ErkenBitirme::TAMAM;
}

void DersYoklama::kapat() {
    if (!acik_) return;
    for (auto& s : tablo_)
        if (s.durum == YoklamaDurumu::BEKLENIYOR) s.durum = YoklamaDurumu::GELMEDI;
    acik_ = false;   // önce kapat: tabloda çıkış okutmayanların devamsızlığı da kesinleşir
    tabloyuYaz();
    devamsizlikGuncelle();
}

bool DersYoklama::tabloyuYaz() {
    std::string icerik = std::string(YOKLAMA_BASLIK) + "\n";
    for (auto& s : tablo_) {
        std::string saat = s.zaman ? tarihSaatMetni(s.zaman).substr(11) : "";
        std::string cikis = s.cikis ? tarihSaatMetni(s.cikis).substr(11) : "";
        // Devamsızlık kesinleşince yazılır (girip henüz çıkmamış öğrencide boş)
        std::string dev = devamsizlikBelli(s) ? devamsizlikMetni(devamsizlikDegeri(s.durum, s.cikis != 0)) : "";
        icerik += alanlariBirlestir({s.ogrenci.numara, s.ogrenci.ad, s.ogrenci.soyad, yoklamaDurumKodu(s.durum), saat,
                                     dev, cikis}) + "\n";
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
        int oturum = 0, geldi = 0, gec = 0, gelmedi = 0, cikis_yok = 0, yalniz_cikis = 0;
        for (size_t i = 1; i < eski.size(); i++)
            if (eski[i].size() >= 8 && eski[i][0] == s.ogrenci.numara) {
                toplam = std::atof(eski[i][3].c_str());
                oturum = std::atoi(eski[i][4].c_str());
                geldi = std::atoi(eski[i][5].c_str());
                gec = std::atoi(eski[i][6].c_str());
                gelmedi = std::atoi(eski[i][7].c_str());
                if (eski[i].size() >= 9) cikis_yok = std::atoi(eski[i][8].c_str());   // V4 öncesi dosyada yok → 0
                if (eski[i].size() >= 10) yalniz_cikis = std::atoi(eski[i][9].c_str());   // V4 dosyasında yok → 0
            }
        toplam += devamsizlikDegeri(s.durum, s.cikis != 0);
        oturum++;
        geldi += s.durum == YoklamaDurumu::GELDI;
        gec += s.durum == YoklamaDurumu::GEC_GELDI;
        gelmedi += s.durum == YoklamaDurumu::GELMEDI;
        cikis_yok += s.durum != YoklamaDurumu::GELMEDI && !s.cikis;
        yalniz_cikis += s.durum == YoklamaDurumu::YALNIZ_CIKIS;
        yeni.push_back({s.ogrenci.numara, s.ogrenci.ad, s.ogrenci.soyad, devamsizlikMetni(toplam),
                        std::to_string(oturum), std::to_string(geldi), std::to_string(gec), std::to_string(gelmedi),
                        std::to_string(cikis_yok), std::to_string(yalniz_cikis)});
    }
    depo_.yaz(yol, csvYaz(yeni));
}

}  // namespace cekirdek
