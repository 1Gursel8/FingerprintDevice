// veri.h — cihazdaki dosyaların okunması/yazılması (ders listesi, ders öğrencileri, şablon tablosu).
// Dosyalar (UTF-8, ';' ayırıcı, ilk satır başlık):
//   /dersler.csv                 kod;ad
//   /<KOD>/ogrenciler.csv        sablon_id;numara;ad;soyad     (sablon_id 0 = henüz kayıt olmadı)
//   /sablonlar.csv               sablon_id;numara;ad;soyad     (AS608'deki her şablonun sahibi; tüm dersler ortak)
//   /<KOD>/yoklama_<tarih>.csv, /<KOD>/sinav_<tarih>.csv ...  (Adım 5, 6b)
#pragma once
#include <string>
#include <vector>
#include "arayuzler.h"

namespace cekirdek {

struct Ogrenci {
    int sablon_id = 0;
    std::string numara, ad, soyad;
    std::string adSoyad() const { return ad + " " + soyad; }
};

struct Ders {
    std::string kod, ad;
};

// "Gömülü Sistemler" → "GOMULUSISTEMLER"; "blm 4021" → "BLM4021" (dosya/klasör adı için, en çok 16 karakter)
std::string dersKoduYap(const std::string& metin);

class Veri {
public:
    explicit Veri(IDepo& depo) : depo_(depo) {}

    // --- dersler ---
    std::vector<Ders> dersler();
    bool dersBul(const std::string& kod, Ders& d);
    // Dersi ekler (varsa adını günceller) ve öğrenci listesini birleştirir: listede olmayanlar eklenir,
    // var olanların şablonu korunur; başka derste parmağı kayıtlı öğrenci aynı şablonla eşlenir.
    // uyarilar: aynı numaranın farklı isimle geldiği durumlar. Dönen değer: dersin öğrenci sayısı (-1 hata)
    int dersEkle(const Ders& d, const std::vector<Ogrenci>& liste, std::vector<std::string>* uyarilar = nullptr);
    // Dersi siler (dersler.csv'den ve /<DERS>/ogrenciler.csv). Yoklama/sınav kayıt dosyaları korunur.
    // sahipsiz: artık hiçbir derste olmayan öğrencilerin şablon numaraları (sensörden silinmeli)
    bool dersSil(const std::string& kod, std::vector<int>& sahipsiz);
    // Öğrenciyi dersten çıkarır; başka dersi kalmadıysa şablonu 'sahipsiz'e yazılır (-1 yoksa). false: bulunamadı
    bool ogrenciSil(const std::string& kod, const std::string& numara, int& sahipsiz);

    // --- dersin öğrencileri ---
    std::vector<Ogrenci> ogrenciler(const std::string& kod);
    bool ogrencileriYaz(const std::string& kod, const std::vector<Ogrenci>& liste);

    // --- şablon tablosu (sensördeki şablonların sahipleri) ---
    std::vector<Ogrenci> sablonlar();
    bool sablonSahibi(int sablon_id, Ogrenci& o);         // şablon → öğrenci
    int numaraninSablonu(const std::string& numara);      // numara → şablon (yoksa 0)
    bool sablonEkle(const Ogrenci& o);
    bool sablonSil(int sablon_id);                         // şablon tablosundan çıkarır
    void tumSablonlariTemizle();                          // tablo boşalır, derslerdeki şablon no'ları 0 olur
    bool baskaDersteVar(const std::string& numara, const std::string& haric);
    int bosSablonId(int kapasite);                        // ilk boş şablon numarası (yoksa -1)

    static std::string dersKlasoru(const std::string& kod) { return "/" + kod; }
    static std::string ogrenciDosyasi(const std::string& kod) { return "/" + kod + "/ogrenciler.csv"; }

private:
    std::vector<Ogrenci> ogrenciDosyasiOku(const std::string& yol);
    bool ogrenciDosyasiYaz(const std::string& yol, const std::vector<Ogrenci>& liste);
    IDepo& depo_;
};

}  // namespace cekirdek
