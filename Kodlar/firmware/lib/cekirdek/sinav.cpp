// sinav.cpp — sınav giriş penceresi, plan, okutma ve geçmiş dosyası.
#include "sinav.h"
#include <cstdlib>
#include <map>
#include "csv.h"
#include "zaman.h"

namespace cekirdek {

const char* sinavDurumKodu(SinavDurumu d) {
    switch (d) {
        case SinavDurumu::GIRDI: return "GIRDI";
        case SinavDurumu::GELMEDI: return "GELMEDI";
        default: return "BEKLENIYOR";
    }
}

const char* sinavKarariKodu(SinavKarari k) {
    switch (k) {
        case SinavKarari::GIRDI: return "GIRDI";
        case SinavKarari::ZATEN_VAR: return "ZATEN_VAR";
        case SinavKarari::HENUZ_ACILMADI: return "HENUZ_ACILMADI";
        case SinavKarari::KAPALI: return "KAPALI";
        case SinavKarari::DERSTE_YOK: return "DERSTE_YOK";
        case SinavKarari::SALON_DOLU: return "SALON_DOLU";
    }
    return "?";
}

SinavKarari sinavPenceresi(int64_t gecen_sn) {
    if (gecen_sn < -SINAV_ONCE_DK * 60) return SinavKarari::HENUZ_ACILMADI;
    if (gecen_sn >= SINAV_SONRA_DK * 60) return SinavKarari::KAPALI;
    return SinavKarari::GIRDI;
}

std::string SinavModu::dosya() const { return "/" + ders_ + "/sinav_" + dosyaDamgasi(baslangic_) + ".csv"; }
std::string SinavModu::planDosyasi() const { return "/" + ders_ + "/sinav_" + dosyaDamgasi(baslangic_) + "_plan.csv"; }

int SinavModu::sayi(SinavDurumu d) const {
    int n = 0;
    for (auto& s : tablo_) n += s.durum == d;
    return n;
}

Gecmis SinavModu::gecmis(const std::string& ders) {
    Gecmis g;
    std::string icerik;
    if (!depo_.oku("/" + ders + "/sinav_gecmisi.csv", icerik)) return g;
    auto satirlar = csvCoz(icerik);
    for (size_t i = 1; i < satirlar.size(); i++)
        if (satirlar[i].size() >= 2) g.insert(ciftYap(satirlar[i][0], satirlar[i][1]));
    return g;
}

bool SinavModu::baslat(const std::string& ders, int64_t baslangic, const Salon& salon, uint32_t tohum) {
    Ders d;
    if (!veri_.dersBul(ders, d) || salon.satir < 1 || salon.sutun < 1) return false;
    ders_ = ders;
    baslangic_ = baslangic;
    salon_ = salon;
    tablo_.clear();
    std::vector<std::string> numaralar;
    for (auto& o : veri_.ogrenciler(ders)) {
        tablo_.push_back({o, SinavDurumu::BEKLENIYOR, -1, 0});
        numaralar.push_back(o.numara);
    }
    // Plan: önceki tüm sınavların komşu çiftleriyle çakışmasız (ya da en az çakışmalı) yerleşim.
    // Geçmiş dosyası satır satır okunup doğrudan öğrenci indeksli matrise yazılır (bellek dostu).
    const int N = (int)numaralar.size();
    std::map<std::string, int> indeks;
    for (int i = 0; i < N; i++) indeks[numaralar[i]] = i;
    std::vector<uint8_t> matris((size_t)N * N, 0);
    depo_.satirlariOku("/" + ders + "/sinav_gecmisi.csv", [&](const std::string& satir) {
        Satir a = alanlaraBol(satir);
        if (a.size() < 2) return;
        auto i = indeks.find(a[0]), j = indeks.find(a[1]);
        if (i != indeks.end() && j != indeks.end()) matris[i->second * N + j->second] = matris[j->second * N + i->second] = 1;
    });
    Rastgele rng(tohum);
    Yerlesim plan = planOlusturMatris(numaralar, salon, matris, rng, PLAN_MAX_ADIM, &plan_adim_, &plan_cakisma_);
    std::string p = "koltuk;numara\n";
    for (int k = 0; k < salon.koltukSayisi(); k++) {
        if (plan[k].empty()) continue;
        p += koltukAdi(k, salon) + ";" + plan[k] + "\n";
        for (auto& s : tablo_) if (s.ogrenci.numara == plan[k]) s.koltuk = k;
    }
    acik_ = true;
    return depo_.yaz(planDosyasi(), p) && tabloyuYaz();
}

bool SinavModu::devamEt(const std::string& ders, int64_t baslangic, const Salon& salon) {
    Ders d;
    if (!veri_.dersBul(ders, d)) return false;
    ders_ = ders;
    baslangic_ = baslangic;
    salon_ = salon;
    tablo_.clear();
    for (auto& o : veri_.ogrenciler(ders)) tablo_.push_back({o, SinavDurumu::BEKLENIYOR, -1, 0});
    std::string icerik;
    if (depo_.oku(planDosyasi(), icerik)) {          // aynı plan
        auto satirlar = csvCoz(icerik);
        for (size_t i = 1; i < satirlar.size(); i++)
            for (auto& s : tablo_)
                if (satirlar[i].size() >= 2 && s.ogrenci.numara == satirlar[i][1]) s.koltuk = koltukNo(satirlar[i][0], salon);
    }
    if (depo_.oku(dosya(), icerik)) {                // girenler
        auto satirlar = csvCoz(icerik);
        for (size_t i = 1; i < satirlar.size(); i++)
            for (auto& s : tablo_)
                if (satirlar[i].size() >= 6 && s.ogrenci.numara == satirlar[i][0] && satirlar[i][3] == "GIRDI") {
                    s.durum = SinavDurumu::GIRDI;
                    int64_t e = 0;
                    if (metindenEpoch(tarihSaatMetni(baslangic).substr(0, 10) + " " + satirlar[i][5], e)) s.zaman = e;
                }
    }
    acik_ = true;
    return true;
}

SinavKarari SinavModu::okutma(const std::string& numara, int64_t simdi, SinavSatiri& satir) {
    SinavSatiri* s = nullptr;
    for (auto& x : tablo_) if (x.ogrenci.numara == numara) s = &x;
    if (!s) return SinavKarari::DERSTE_YOK;
    satir = *s;
    if (s->durum == SinavDurumu::GIRDI) return SinavKarari::ZATEN_VAR;   // koltuk yeniden gösterilir
    SinavKarari k = sinavPenceresi(simdi - baslangic_);
    if (k != SinavKarari::GIRDI) return k;
    if (s->koltuk < 0) return SinavKarari::SALON_DOLU;                    // plana girmedi (öğrenci > koltuk)
    s->durum = SinavDurumu::GIRDI;
    s->zaman = simdi;
    tabloyuYaz();   // önce dosya, sonra geri bildirim
    satir = *s;
    return SinavKarari::GIRDI;
}

int SinavModu::plandisi() const {
    int n = 0;
    for (auto& s : tablo_) n += s.koltuk < 0;
    return n;
}

Yerlesim SinavModu::oturan() const {
    Yerlesim y(salon_.koltukSayisi());
    for (auto& s : tablo_)
        if (s.durum == SinavDurumu::GIRDI && s.koltuk >= 0) y[s.koltuk] = s.ogrenci.numara;
    return y;
}

void SinavModu::kapat() {
    if (!acik_) return;
    for (auto& s : tablo_)
        if (s.durum == SinavDurumu::BEKLENIYOR) s.durum = SinavDurumu::GELMEDI;
    tabloyuYaz();
    // gerçekten oturanların komşu çiftleri geçmişe eklenir
    const std::string yol = "/" + ders_ + "/sinav_gecmisi.csv";
    if (!depo_.var(yol)) depo_.yaz(yol, "numara1;numara2;sinav\n");
    std::string ek;
    for (auto& c : komsuCiftleri(oturan(), salon_)) ek += c.first + ";" + c.second + ";" + dosyaDamgasi(baslangic_) + "\n";
    if (!ek.empty()) depo_.ekle(yol, ek);
    acik_ = false;
}

bool SinavModu::tabloyuYaz() {
    std::string icerik = "numara;ad;soyad;durum;koltuk;saat\n";
    for (auto& s : tablo_)
        icerik += alanlariBirlestir({s.ogrenci.numara, s.ogrenci.ad, s.ogrenci.soyad, sinavDurumKodu(s.durum),
                                     s.durum == SinavDurumu::GIRDI ? koltukAdi(s.koltuk, salon_) : "",
                                     s.zaman ? tarihSaatMetni(s.zaman).substr(11) : ""}) + "\n";
    return depo_.yaz(dosya(), icerik);
}

}  // namespace cekirdek
