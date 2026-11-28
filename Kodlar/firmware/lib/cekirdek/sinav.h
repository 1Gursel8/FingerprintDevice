// sinav.h — Sınav Modu (Adım 6b, KARARLAR R5, R6, R6b, R7).
// Site: ders + başlangıç saati + salon (satır × sütun). Giriş penceresi: başlangıçtan 15 dk ÖNCE → 5 dk SONRA.
// Sınav başlatılınca o dersin geçmişiyle (önceki sınavlardaki komşu çiftleri) oturma PLANI hazırlanır.
// Okutma = yoklama (GİRDİ) + plandaki koltuk. Pencere kapanınca okutmayanlar GELMEDİ; oturanların komşu çiftleri
// geçmişe eklenir.
// Dosyalar: /<DERS>/sinav_<YYYYMMDD_HHMM>.csv        numara;ad;soyad;durum;koltuk;saat
//           /<DERS>/sinav_<YYYYMMDD_HHMM>_plan.csv   koltuk;numara   (yeniden başlatmada aynı plan)
//           /<DERS>/sinav_gecmisi.csv                numara1;numara2;sinav
#pragma once
#include <string>
#include <vector>
#include "arayuzler.h"
#include "oturma.h"
#include "veri.h"

namespace cekirdek {

constexpr int SINAV_ONCE_DK = 15;
constexpr int SINAV_SONRA_DK = 5;
constexpr int PLAN_MAX_ADIM = 3000;

enum class SinavDurumu { BEKLENIYOR, GIRDI, GELMEDI };
const char* sinavDurumKodu(SinavDurumu d);
enum class SinavKarari { GIRDI, ZATEN_VAR, HENUZ_ACILMADI, KAPALI, DERSTE_YOK, SALON_DOLU };
const char* sinavKarariKodu(SinavKarari k);

// Saf kural: başlangıçtan bu yana geçen saniyeye göre giriş açık mı? (GIRDI = açık)
SinavKarari sinavPenceresi(int64_t gecen_sn);

struct SinavSatiri {
    Ogrenci ogrenci;
    SinavDurumu durum = SinavDurumu::BEKLENIYOR;
    int koltuk = -1;     // plandaki koltuk (-1: plana girmedi)
    int64_t zaman = 0;
};

class SinavModu {
public:
    SinavModu(Veri& veri, IDepo& depo) : veri_(veri), depo_(depo) {}

    bool baslat(const std::string& ders, int64_t baslangic, const Salon& salon, uint32_t tohum);
    bool devamEt(const std::string& ders, int64_t baslangic, const Salon& salon);
    SinavKarari okutma(const std::string& numara, int64_t simdi, SinavSatiri& satir);
    bool suresiDoldu(int64_t simdi) const { return acik_ && simdi - baslangic_ >= SINAV_SONRA_DK * 60; }
    void kapat();

    Gecmis gecmis(const std::string& ders);   // /<DERS>/sinav_gecmisi.csv
    bool acik() const { return acik_; }
    const std::string& ders() const { return ders_; }
    int64_t baslangic() const { return baslangic_; }
    const Salon& salon() const { return salon_; }
    std::string dosya() const;
    const std::vector<SinavSatiri>& tablo() const { return tablo_; }
    Yerlesim oturan() const;            // şu an girmiş öğrencilerin yerleşimi
    int sayi(SinavDurumu d) const;
    int planCakismasi() const { return plan_cakisma_; }
    int planAdimi() const { return plan_adim_; }
    int plandisi() const;   // koltuk sayısı yetmediği için plana giremeyen öğrenci sayısı

private:
    bool tabloyuYaz();
    std::string planDosyasi() const;
    Veri& veri_;
    IDepo& depo_;
    bool acik_ = false;
    std::string ders_;
    int64_t baslangic_ = 0;
    Salon salon_;
    std::vector<SinavSatiri> tablo_;
    int plan_cakisma_ = 0, plan_adim_ = 0;
};

}  // namespace cekirdek
