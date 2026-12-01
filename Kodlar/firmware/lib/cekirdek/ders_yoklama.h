// ders_yoklama.h — Ders Yoklama Modu (Adım 5, KARARLAR R4).
// Site dersi ve BAŞLANGIÇ SAATİNİ gönderir. Başlangıçtan itibaren:
//   −15–0 dk → GELDİ      (başlangıçtan en çok 15 dk önce okutulabilir; daha önce: "henüz açılmadı")
//   0–15 dk  → GELDİ      (0 devamsızlık)
//   15–30 dk → GEÇ GELDİ  (0,5 devamsızlık)
//   30 dk    → GİRİŞ kapanır; okutmayanlar GELMEDİ (1 devamsızlık). Oturum açık kalır (çıkış beklenir).
// Çıkış okutması (V4, KARARLAR R4d): ders bitiminden 15 dk önce açılır, 10 dk sonra kapanır.
//   Çıkış okutmayan: GELDİ → 0,5 · GEÇ GELDİ → 1 devamsızlık. Oturum bitişten 10 dk sonra kendiliğinden kapanır.
// Ders süresi en az 50 dk; "erken bitir" de en erken 50. dakikada yapılır: bitiş = şimdi, çıkış hemen açılır.
// Tablo her okutmada /<DERS>/yoklama_<YYYYMMDD_HHMM>.csv dosyasına yazılır; kapanışta /<DERS>/devamsizlik.csv güncellenir.
#pragma once
#include <string>
#include <vector>
#include "arayuzler.h"
#include "veri.h"

namespace cekirdek {

constexpr int YOKLAMA_ONCE_DK = 15;   // yoklama başlangıçtan bu kadar önce açılır
constexpr int GELDI_SINIRI_DK = 15;
constexpr int GEC_SINIRI_DK = 30;     // giriş bu dakikada kapanır
constexpr int MIN_DERS_DK = 50;       // ders süresi (erken bitirme dahil) en az
constexpr int MAX_DERS_DK = 300;      // yanlış girişe karşı üst sınır
constexpr int CIKIS_ONCE_DK = 15;     // çıkış okutması bitişten bu kadar önce açılır
constexpr int CIKIS_SONRA_DK = 10;    // ... ve bu kadar sonra kapanır (oturum da kapanır)

enum class YoklamaDurumu { BEKLENIYOR, GELDI, GEC_GELDI, GELMEDI };
const char* yoklamaDurumKodu(YoklamaDurumu d);    // dosyada: BEKLENIYOR, GELDI, GEC_GELDI, GELMEDI
const char* yoklamaDurumMetni(YoklamaDurumu d);   // ekranda: "GELDİ", "GEÇ GELDİ" ...
double devamsizlikDegeri(YoklamaDurumu d, bool cikis);   // GELDİ 0/0,5 · GEÇ 0,5/1 · GELMEDİ 1 (çıkış var/yok)
YoklamaDurumu yoklamaDurumCoz(const std::string& kod);

// Saf kural: başlangıçtan bu yana geçen saniyeye göre karar (GELMEDI = giriş kapalı)
YoklamaDurumu yoklamaKurali(int64_t gecen_sn);

struct YoklamaSatiri {
    Ogrenci ogrenci;
    YoklamaDurumu durum = YoklamaDurumu::BEKLENIYOR;
    int64_t zaman = 0;   // giriş okutma zamanı (epoch sn), okutmadıysa 0
    int64_t cikis = 0;   // çıkış okutma zamanı, okutmadıysa 0
};

enum class OkutmaKarari { GELDI, GEC_GELDI, ZATEN_VAR, KAPALI, DERSTE_YOK, HENUZ_ACILMADI,
                          CIKIS_ALINDI, ZATEN_CIKTI };
enum class ErkenBitirme { TAMAM, SURE_DOLMADI, ZATEN_BITTI };

class DersYoklama {
public:
    DersYoklama(Veri& veri, IDepo& depo) : veri_(veri), depo_(depo) {}

    bool baslat(const std::string& ders, int64_t baslangic, int sure_dk = MIN_DERS_DK);   // ders yoksa false
    // Yeniden başlatmada dosyadan tabloyu kurar. bitis: ders bitişi (0 = eski kayıt → başlangıç + 50 dk)
    bool devamEt(const std::string& ders, int64_t baslangic, int64_t bitis = 0);
    OkutmaKarari okutma(const std::string& numara, int64_t simdi, YoklamaSatiri& satir);
    // 30. dakikada girişi kapatır (okutmayanlar GELMEDİ olur, tablo yazılır); bu çağrıda kapandıysa true
    bool girisiKapat(int64_t simdi);
    // Dersi şimdi bitirir: çıkış okutması hemen açılır, oturum 10 dk sonra kapanır (en erken 50. dakikada)
    ErkenBitirme erkenBitir(int64_t simdi);
    bool suresiDoldu(int64_t simdi) const { return acik_ && simdi >= kapanis(); }
    void kapat();

    bool acik() const { return acik_; }
    const std::string& ders() const { return ders_; }
    int64_t baslangic() const { return baslangic_; }
    int64_t bitis() const { return bitis_; }                                      // ders bitişi
    int64_t cikisAcilis() const { return bitis_ - CIKIS_ONCE_DK * 60; }
    int64_t kapanis() const { return bitis_ + CIKIS_SONRA_DK * 60; }              // oturum kapanışı
    bool cikisAcik(int64_t simdi) const { return simdi >= cikisAcilis() && simdi < kapanis(); }
    int cikanSayisi() const;
    // Kesinleşmiş devamsızlık: çıkış okuttu / gelmedi / oturum kapandı. Henüz belli değilse false
    bool devamsizlikBelli(const YoklamaSatiri& s) const;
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
    int64_t bitis_ = 0;
    bool giris_kapandi_ = false;
    std::vector<YoklamaSatiri> tablo_;
};

}  // namespace cekirdek
