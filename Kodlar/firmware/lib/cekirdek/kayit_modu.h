// kayit_modu.h — Kayıt Modu (Adım 2): seçilen dersin öğrenci listesini SIRAYLA dolaşıp parmak izi kaydeder.
// Her öğrenci için: OKUT1 (tampon 1; parmak zaten kayıtlı mı diye aranır) → KALDIR → OKUT2 (tampon 2)
//   → RegModel → Store(ilk boş şablon no) → /<DERS>/ogrenciler.csv ve /sablonlar.csv güncellenir → sıradaki.
// Öğrencinin başka bir dersten şablonu varsa okutma istenmez, aynı şablon kullanılır (KARARLAR R1).
#pragma once
#include <string>
#include <vector>
#include "arayuzler.h"
#include "parmak_okuyucu.h"
#include "veri.h"

namespace cekirdek {

enum class KayitAdim { KAPALI, OKUT1, KALDIR, OKUT2, BITTI };
const char* kayitAdimAdi(KayitAdim a);

struct KayitDurumu {
    KayitAdim adim = KayitAdim::KAPALI;
    std::string ders;
    int sira = 0;          // listedeki sıra (0'dan)
    int toplam = 0;        // dersteki öğrenci sayısı
    Ogrenci ogrenci;       // şu an kaydı alınan öğrenci
    int kaydedilen = 0;    // bu oturumda yeni şablon kaydedilen
    int yeniden = 0;       // başka dersten şablonu kullanılan
    int atlanan = 0;
    int hatali_okutma = 0; // uyuşmazlık / zaten kayıtlı / kötü görüntü sayısı
};

class KayitModu {
public:
    KayitModu(ISensor& sensor, Veri& veri) : sensor_(sensor), veri_(veri) {}

    // Dersin kaydı başlar; kayıtsız ilk öğrenciye gelinir. Ders yoksa false.
    bool baslat(const std::string& ders, Mesaj& m);
    // Okuyucu olayını işler; ekranda gösterilecek kısa mesaj varsa m'ye yazar ve true döner
    bool olay(OkumaOlayi e, Mesaj& m);
    void atla(Mesaj& m);     // sıradaki öğrenciye geç (BTN2 / siteden)
    void bitir();            // moddan çık

    bool aktif() const { return d_.adim != KayitAdim::KAPALI && d_.adim != KayitAdim::BITTI; }
    int istenenTampon() const { return d_.adim == KayitAdim::OKUT2 ? 2 : 1; }
    const KayitDurumu& durum() const { return d_; }
    Mesaj istemEkrani() const;   // bekleme ekranı: sıradaki öğrenci ve adım

private:
    void sonrakiOgrenci(Mesaj& m);
    ISensor& sensor_;
    Veri& veri_;
    KayitDurumu d_;
    std::vector<Ogrenci> liste_;
    int sahipsiz_id_ = 0;   // okutma 1'de sensörde bulunan ama tabloda sahibi olmayan şablon (üzerine yazılır)
};

}  // namespace cekirdek
