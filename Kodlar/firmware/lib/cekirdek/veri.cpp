// veri.cpp — cihaz dosyalarının biçimi ve okunması/yazılması.
#include "veri.h"
#include <cstdlib>
#include "csv.h"

namespace cekirdek {

static const char* OGRENCI_BASLIK = "sablon_id;numara;ad;soyad";

std::string dersKoduYap(const std::string& metin) {
    // Türkçe harfleri ASCII büyük harfe çevir, harf/rakam dışını at
    static const struct { const char* tr; char ascii; } tablo[] = {
        {"ç", 'C'}, {"Ç", 'C'}, {"ğ", 'G'}, {"Ğ", 'G'}, {"ı", 'I'}, {"İ", 'I'},
        {"ö", 'O'}, {"Ö", 'O'}, {"ş", 'S'}, {"Ş", 'S'}, {"ü", 'U'}, {"Ü", 'U'}};
    std::string kod;
    for (size_t i = 0; i < metin.size() && kod.size() < 16;) {
        unsigned char c = (unsigned char)metin[i];
        if (c < 0x80) {
            if (c >= 'a' && c <= 'z') kod += (char)(c - 32);
            else if ((c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')) kod += (char)c;
            i++;
            continue;
        }
        bool bulundu = false;
        for (auto& t : tablo) {
            size_t n = std::char_traits<char>::length(t.tr);
            if (metin.compare(i, n, t.tr) == 0) { kod += t.ascii; i += n; bulundu = true; break; }
        }
        if (!bulundu) i++;   // tanınmayan çok baytlı karakter atlanır
    }
    return kod;
}

// ---------------- dersler ----------------
std::vector<Ders> Veri::dersler() {
    std::vector<Ders> liste;
    std::string icerik;
    if (!depo_.oku("/dersler.csv", icerik)) return liste;
    auto satirlar = csvCoz(icerik);
    for (size_t i = 1; i < satirlar.size(); i++)
        if (satirlar[i].size() >= 2) liste.push_back({satirlar[i][0], satirlar[i][1]});
    return liste;
}

bool Veri::dersBul(const std::string& kod, Ders& d) {
    for (auto& x : dersler())
        if (x.kod == kod) { d = x; return true; }
    return false;
}

int Veri::dersEkle(const Ders& d, const std::vector<Ogrenci>& liste) {
    Ders ders{dersKoduYap(d.kod.empty() ? d.ad : d.kod), alanTemizle(d.ad)};
    if (ders.kod.empty()) return -1;
    // ders listesi
    auto tum = dersler();
    bool var = false;
    for (auto& x : tum)
        if (x.kod == ders.kod) { x.ad = ders.ad; var = true; }
    if (!var) tum.push_back(ders);
    std::vector<Satir> satirlar{{"kod", "ad"}};
    for (auto& x : tum) satirlar.push_back({x.kod, x.ad});
    if (!depo_.yaz("/dersler.csv", csvYaz(satirlar))) return -1;
    // öğrenci listesini birleştir (sıra korunur, yeni gelenler sona)
    auto mevcut = ogrenciler(ders.kod);
    for (auto o : liste) {
        o.numara = alanTemizle(o.numara);
        o.ad = alanTemizle(o.ad);
        o.soyad = alanTemizle(o.soyad);
        if (o.numara.empty()) continue;
        bool bulundu = false;
        for (auto& m : mevcut)
            if (m.numara == o.numara) { m.ad = o.ad; m.soyad = o.soyad; bulundu = true; }
        if (!bulundu) { o.sablon_id = 0; mevcut.push_back(o); }
    }
    if (!ogrencileriYaz(ders.kod, mevcut)) return -1;
    return (int)mevcut.size();
}

// ---------------- öğrenci dosyaları ----------------
std::vector<Ogrenci> Veri::ogrenciDosyasiOku(const std::string& yol) {
    std::vector<Ogrenci> liste;
    std::string icerik;
    if (!depo_.oku(yol, icerik)) return liste;
    auto satirlar = csvCoz(icerik);
    for (size_t i = 1; i < satirlar.size(); i++) {
        const auto& s = satirlar[i];
        if (s.size() < 4) continue;
        Ogrenci o;
        o.sablon_id = std::atoi(s[0].c_str());
        o.numara = s[1]; o.ad = s[2]; o.soyad = s[3];
        liste.push_back(o);
    }
    return liste;
}

bool Veri::ogrenciDosyasiYaz(const std::string& yol, const std::vector<Ogrenci>& liste) {
    std::string icerik = std::string(OGRENCI_BASLIK) + "\n";
    for (auto& o : liste)
        icerik += alanlariBirlestir({std::to_string(o.sablon_id), o.numara, o.ad, o.soyad}) + "\n";
    return depo_.yaz(yol, icerik);
}

std::vector<Ogrenci> Veri::ogrenciler(const std::string& kod) { return ogrenciDosyasiOku(ogrenciDosyasi(kod)); }
bool Veri::ogrencileriYaz(const std::string& kod, const std::vector<Ogrenci>& liste) {
    return ogrenciDosyasiYaz(ogrenciDosyasi(kod), liste);
}

// ---------------- şablon tablosu ----------------
std::vector<Ogrenci> Veri::sablonlar() { return ogrenciDosyasiOku("/sablonlar.csv"); }

bool Veri::sablonSahibi(int sablon_id, Ogrenci& o) {
    for (auto& x : sablonlar())
        if (x.sablon_id == sablon_id) { o = x; return true; }
    return false;
}

int Veri::numaraninSablonu(const std::string& numara) {
    for (auto& x : sablonlar())
        if (x.numara == numara) return x.sablon_id;
    return 0;
}

bool Veri::sablonEkle(const Ogrenci& o) {
    auto liste = sablonlar();
    liste.push_back(o);
    return ogrenciDosyasiYaz("/sablonlar.csv", liste);
}

int Veri::bosSablonId(int kapasite) {
    auto liste = sablonlar();
    for (int id = 1; id <= kapasite; id++) {
        bool dolu = false;
        for (auto& x : liste) if (x.sablon_id == id) { dolu = true; break; }
        if (!dolu) return id;
    }
    return -1;
}

}  // namespace cekirdek
