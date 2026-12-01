// ders_yoklama.h — Ders Yoklama Modu (Adım 5, KARARLAR R4).
// Site dersi ve BAŞLANGIÇ SAATİNİ gönderir. Başlangıçtan itibaren:
//   −15–0 dk → GELDİ      (başlangıçtan en çok 15 dk önce okutulabilir; daha önce: "henüz açılmadı")
//   0–15 dk  → GELDİ      (0 devamsızlık)
//   15–30 dk → GEÇ GELDİ  (0,5 devamsızlık)
//   30 dk    → GİRİŞ kapanır; okutmayanlar GELMEDİ (1 devamsızlık). Oturum açık kalır (çıkış beklenir).
// Çıkış okutması (V4, KARARLAR R4d): ders bitiminden 15 dk önce açılır, 10 dk sonra kapanır.
//   Çıkış okutmayan: GELDİ → 0,5 · GEÇ GELDİ → 1 devamsızlık. Oturum bitişten 10 dk sonra kendiliğinden kapanır.
//   Girişi olmayıp yalnız çıkış okutan: YALNIZ_CIKIS → 0,5 devamsızlık (DonanımV1, R4f).
// Ders en az 50 dk olacak şekilde BAŞLATILIR. "Erken bitir" ise 30. dakikadan (giriş kapanınca) itibaren yapılabilir:
// bitiş = şimdi, çıkış hemen açılır ve 15 dk açık kalır (DonanımV1, R4e).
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
constexpr int MIN_DERS_DK = 50;       // ders en az bu kadar sürecek şekilde başlatılır
constexpr int MAX_DERS_DK = 300;      // yanlış girişe karşı üst sınır
constexpr int CIKIS_ONCE_DK = 15;     // çıkış okutması bitişten bu kadar önce açılır
constexpr int CIKIS_SONRA_DK = 10;    // ... ve bu kadar sonra kapanır (oturum da kapanır)
constexpr int ERKEN_BITIRME_DK = GEC_SINIRI_DK;   // en erken bu dakikada bitirilebilir (giriş kapandıktan sonra)
constexpr int ERKEN_CIKIS_DK = 15;    // erken bitirilince çıkış okutması bu kadar açık kalır

enum class YoklamaDurumu { BEKLENIYOR, GELDI, GEC_GELDI, GELMEDI, YALNIZ_CIKIS };   // YALNIZ_CIKIS: girişi yok, çıkışı var
const char* yoklamaDurumKodu(YoklamaDurumu d);    // dosyada: BEKLENIYOR, GELDI, GEC_GELDI, GELMEDI, YALNIZ_CIKIS
const char* yoklamaDurumMetni(YoklamaDurumu d);   // ekranda: "GELDİ", "GEÇ GELDİ" ...
double devamsizlikDegeri(YoklamaDurumu d, bool cikis);   // GELDİ 0/0,5 · GEÇ 0,5/1 (çıkış var/yok) · YALNIZ ÇIKIŞ 0,5 · GELMEDİ 1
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
                          CIKIS_ALINDI, ZATEN_CIKTI, YALNIZ_CIKIS };
enum class ErkenBitirme { TAMAM, SURE_DOLMADI, ZATEN_BITTI };

class DersYoklama {
public:
    DersYoklama(Veri& veri, IDepo& depo) : veri_(veri), depo_(depo) {}

    bool baslat(const std::string& ders, int64_t baslangic, int sure_dk = MIN_DERS_DK);   // ders yoksa false
    // Yeniden başlatmada dosyadan tabloyu kurar. bitis: ders bitişi (0 = eski kayıt → başlangıç + 50 dk)
    // cikis_acilis / kapanis: erken bitirilen dersin çıkış penceresi (0 = eski kayıt → bitişe göre hesaplanır)
    bool devamEt(const std::string& ders, int64_t baslangic, int64_t bitis = 0, int64_t cikis_acilis = 0,
                 int64_t kapanis = 0);
    OkutmaKarari okutma(const std::string& numara, int64_t simdi, YoklamaSatiri& satir);
    // 30. dakikada girişi kapatır (okutmayanlar GELMEDİ olur, tablo yazılır); bu çağrıda kapandıysa true
    bool girisiKapat(int64_t simdi);
    // Dersi şimdi bitirir: çıkış okutması hemen açılır, 15 dk sonra oturum kapanır (en erken 30. dakikada)
    ErkenBitirme erkenBitir(int64_t simdi);
    bool suresiDoldu(int64_t simdi) const { return acik_ && simdi >= kapanis(); }
    void kapat();

    bool acik() const { return acik_; }
    const std::string& ders() const { return ders_; }
    int64_t baslangic() const { return baslangic_; }
    int64_t bitis() const { return bitis_; }                                      // ders bitişi
    int64_t cikisAcilis() const { return cikis_acilis_; }                         // çıkış okutmasının açılışı
    int64_t kapanis() const { return kapanis_; }                                  // çıkışın ve oturumun kapanışı
    bool cikisAcik(int64_t simdi) const { return simdi >= cikisAcilis() && simdi < kapanis(); }
    int cikanSayisi() const;
    // Kesinleşmiş devamsızlık: çıkış okuttu / gelmedi / oturum kapandı. Henüz belli değilse false
    bool devamsizlikBelli(const YoklamaSatiri& s) const;
    std::string dosya() const;
    const std::vector<YoklamaSatiri>& tablo() const { return tablo_; }
    int sayi(YoklamaDurumu d) const;

private:
    void bitisAyarla(int64_t bitis);   // planlanan bitiş ve ona bağlı çıkış penceresi
    bool tabloyuYaz();
    void devamsizlikGuncelle();
    Veri& veri_;
    IDepo& depo_;
    bool acik_ = false;
    std::string ders_;
    int64_t baslangic_ = 0;
    int64_t bitis_ = 0;
    int64_t cikis_acilis_ = 0;
    int64_t kapanis_ = 0;
    bool giris_kapandi_ = false;
    std::vector<YoklamaSatiri> tablo_;
};

}  // namespace cekirdek
