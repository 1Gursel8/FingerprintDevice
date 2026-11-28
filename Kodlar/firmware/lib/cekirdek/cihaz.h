// cihaz.h — cihazın beyni: modları (BEKLEME, KAYIT, DERS, SINAV) yönetir, okuyucu olaylarını ilgili moda
// yönlendirir, ekranı/LED'i/buzzer'ı sürer, olay günlüğü tutar ve JSON komutlarını işler.
// ESP32'de main.cpp, Mac'te sanal cihaz bu sınıfı aynı şekilde kullanır.
#pragma once
#include <deque>
#include <functional>
#include <string>
#include "arayuzler.h"
#include "ders_yoklama.h"
#include "kayit_modu.h"
#include "sinav.h"
#include "parmak_okuyucu.h"
#include "tanima.h"
#include "veri.h"

namespace cekirdek {

enum class Mod { BEKLEME, KAYIT, DERS, SINAV };
const char* modAdi(Mod m);

// Siteye canlı gönderilen olay (okutma, kayıt, mod değişimi)
struct Olay {
    long no = 0;
    int64_t zaman = 0;
    std::string tur;       // KAYIT, TANIMA, YOKLAMA, SINAV, SISTEM
    std::string ders, numara, ad_soyad, durum, koltuk, ayrinti;
};

class Cihaz {
public:
    Cihaz(ISensor& sensor, IGeriBildirim& gb, IDepo& depo);

    void baslat(uint32_t ms, int64_t simdi);   // sensörü başlatır, bekleme ekranını çizer
    void adim(uint32_t ms, int64_t simdi);     // loop() her turda çağırır (bloklamaz)
    // JSON komut: {"komut":"...", ...} → JSON cevap {"ok":bool,"mesaj":"..."}
    std::string komut(const std::string& json, uint32_t ms, int64_t simdi);

    // Butonlar: 1 = cihaz bilgisi (3 sn), 2 = kayıt modunda sıradaki öğrenciye geç
    void buton(int no, uint32_t ms, int64_t simdi);
    // "saat_ayarla" komutu gelince çağrılır (ESP32: RTC'ye yazar, sanal cihaz: kendi saatini kaydırır)
    void saatAyarlayici(std::function<void(int64_t)> f) { saat_ayar_ = f; }
    // Bilgi ekranında görünecek ağ bilgileri
    void agBilgisi(const std::string& wifi, const std::string& ip) { wifi_ = wifi; ip_ = ip; }

    Mod mod() const { return mod_; }
    bool sensorOk() const { return sensor_ok_; }
    const Mesaj& ekran() const { return ekran_; }
    uint32_t ekranBaslangic() const { return ekran_ms_; }
    const std::deque<Olay>& olaylar() const { return olaylar_; }
    long sonOlayNo() const { return son_olay_no_; }
    Veri& veri() { return veri_; }
    IDepo& depo() { return depo_; }
    KayitModu& kayit() { return kayit_; }
    DersYoklama& yoklama() { return yoklama_; }
    SinavModu& sinav() { return sinav_; }
    const std::string& sonOturum() const { return son_oturum_; }
    // Her açılışta değişen kimlik: olay numaraları yeniden başlatmada 1'den başlar, istemci bunu bununla anlar
    uint32_t acilis() const { return acilis_; }
    // Saat makul mü? (RTC pili yoksa elektrik kesintisinde saat 2000'e döner → yoklama kararları yanlış olur)
    static bool saatGecerli(int64_t simdi) { return simdi >= SAAT_ALT_SINIR; }
    static constexpr int64_t SAAT_ALT_SINIR = 1735689600;   // 2025-01-01 00:00
    // Oturum en fazla bu kadar dakika sonrası için başlatılabilir (ertesi güne yanlışlıkla başlatmayı önler)
    static constexpr int ILERI_BASLATMA_DK = 30;   // "DERS", "SINAV" ya da "" (site son tabloyu gösterir)
    // Sınav planı için rastgele tohum kaynağı (ESP32: esp_random; varsayılan: saat)
    void tohumKaynagi(std::function<uint32_t()> f) { tohum_ = f; }
    ISensor& sensor() { return sensor_; }

private:
    void goster(const Mesaj& m, uint32_t ms);
    Mesaj beklemeEkrani(int64_t simdi);       // saat geçersizse uyarı ekler
    Mesaj beklemeEkraniModu(int64_t simdi);   // moda göre bekleme ekranı
    void olayEkle(Olay o, int64_t simdi);
    void okumaOlayi(OkumaOlayi e, uint32_t ms, int64_t simdi);
    void dersOkutmasi(const TanimaSonucu& t, uint32_t ms, int64_t simdi);
    void sinavOkutmasi(const TanimaSonucu& t, uint32_t ms, int64_t simdi);
    void oturumKaydet();          // açık oturumu /oturum.json'a yazar (yeniden başlatmada devam için)
    void oturumKapat(int64_t simdi, const char* neden);

    ISensor& sensor_;
    IGeriBildirim& gb_;
    Veri veri_;
    ParmakOkuyucu okuyucu_;
    KayitModu kayit_;
    IDepo& depo_;
    DersYoklama yoklama_;
    SinavModu sinav_;
    std::function<uint32_t()> tohum_;
    std::string son_oturum_;
    uint32_t acilis_ = 0;
    Mod mod_ = Mod::BEKLEME;
    bool sensor_ok_ = false;
    Mesaj ekran_;
    uint32_t ekran_ms_ = 0;
    std::deque<Olay> olaylar_;
    long son_olay_no_ = 0;
    uint32_t son_sensor_deneme_ = 0;
    std::function<void(int64_t)> saat_ayar_;
    std::string wifi_ = "-", ip_ = "-";
};

}  // namespace cekirdek
