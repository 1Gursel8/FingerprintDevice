// ders_yoklama.h — Ders Yoklama Modu (Adım 5, KARARLAR R4).
// Site dersi ve BAŞLANGIÇ SAATİNİ gönderir. Başlangıçtan itibaren:
//   −15–0 dk → GELDİ      (başlangıçtan en çok 15 dk önce okutulabilir; daha önce: "henüz açılmadı")
//   0–15 dk  → GELDİ      (0 devamsızlık)
//   15–30 dk → GEÇ GELDİ  (0,5 devamsızlık)
//   30 dk    → yoklama kapanır; okutmayanlar GELMEDİ (1 devamsızlık)
// Tablo her okutmada /<DERS>/yoklama_<YYYYMMDD_HHMM>.csv dosyasına yazılır; kapanışta /<DERS>/devamsizlik.csv güncellenir.
#pragma once
#include <string>
#include <vector>
#include "arayuzler.h"
#include "veri.h"

namespace cekirdek {

constexpr int YOKLAMA_ONCE_DK = 15;   // yoklama başlangıçtan bu kadar önce açılır
constexpr int GELDI_SINIRI_DK = 15;
constexpr int GEC_SINIRI_DK = 30;

enum class YoklamaDurumu { BEKLENIYOR, GELDI, GEC_GELDI, GELMEDI };
const char* yoklamaDurumKodu(YoklamaDurumu d);    // dosyada: BEKLENIYOR, GELDI, GEC_GELDI, GELMEDI
const char* yoklamaDurumMetni(YoklamaDurumu d);   // ekranda: "GELDİ", "GEÇ GELDİ" ...
double devamsizlikDegeri(YoklamaDurumu d);        // 0 / 0,5 / 1
YoklamaDurumu yoklamaDurumCoz(const std::string& kod);

// Saf kural: başlangıçtan bu yana geçen saniyeye göre karar (GELMEDI = giriş kapalı)
YoklamaDurumu yoklamaKurali(int64_t gecen_sn);

struct YoklamaSatiri {
    Ogrenci ogrenci;
    YoklamaDurumu durum = YoklamaDurumu::BEKLENIYOR;
    int64_t zaman = 0;   // okutma zamanı (epoch sn), okutmadıysa 0
};

enum class OkutmaKarari { GELDI, GEC_GELDI, ZATEN_VAR, KAPALI, DERSTE_YOK, HENUZ_ACILMADI };

class DersYoklama {
public:
    DersYoklama(Veri& veri, IDepo& depo) : veri_(veri), depo_(depo) {}

    bool baslat(const std::string& ders, int64_t baslangic);   // ders yoksa false
    bool devamEt(const std::string& ders, int64_t baslangic);  // yeniden başlatmada dosyadan tabloyu kurar
    OkutmaKarari okutma(const std::string& numara, int64_t simdi, YoklamaSatiri& satir);
    bool suresiDoldu(int64_t simdi) const { return acik_ && simdi - baslangic_ >= GEC_SINIRI_DK * 60; }
    void kapat();

    bool acik() const { return acik_; }
    const std::string& ders() const { return ders_; }
    int64_t baslangic() const { return baslangic_; }
    std::string dosya() const;
    const std::vector<YoklamaSatiri>& tablo() const { return tablo_; }
    int sayi(YoklamaDurumu d) const;

private:
    bool tabloyuYaz();
    void devamsizlikGuncelle();
    Veri& veri_;
    IDepo& depo_;
    bool acik_ = false;
    std::string ders_;
    int64_t baslangic_ = 0;
    std::vector<YoklamaSatiri> tablo_;
};

}  // namespace cekirdek
