// kayit_modu.cpp — sıralı parmak izi kaydı.
#include "kayit_modu.h"

namespace cekirdek {

static const uint32_t KISA = 1500;   // kısa bilgi mesajlarının ekranda kalma süresi (ms)

const char* kayitAdimAdi(KayitAdim a) {
    switch (a) {
        case KayitAdim::KAPALI: return "KAPALI";
        case KayitAdim::OKUT1: return "OKUT1";
        case KayitAdim::KALDIR: return "KALDIR";
        case KayitAdim::OKUT2: return "OKUT2";
        case KayitAdim::BITTI: return "BITTI";
    }
    return "?";
}

bool KayitModu::baslat(const std::string& ders, Mesaj& m) {
    Ders d;
    if (!veri_.dersBul(ders, d)) return false;
    d_ = KayitDurumu();
    d_.ders = ders;
    liste_ = veri_.ogrenciler(ders);
    d_.toplam = (int)liste_.size();
    d_.sira = 0;
    sonrakiOgrenci(m);
    return true;
}

// d_.sira'dan başlayarak şablonu olmayan ilk öğrenciyi bulur.
// Başka dersten şablonu olanlara okutma yaptırmadan aynı şablonu verir.
void KayitModu::sonrakiOgrenci(Mesaj& m) {
    for (; d_.sira < (int)liste_.size(); d_.sira++) {
        Ogrenci& o = liste_[d_.sira];
        if (o.sablon_id != 0) continue;                     // zaten kayıtlı
        int id = veri_.numaraninSablonu(o.numara);
        if (id > 0) {                                       // başka dersten kayıtlı → aynı şablon
            o.sablon_id = id;
            veri_.ogrencileriYaz(d_.ders, liste_);
            d_.yeniden++;
            continue;
        }
        d_.ogrenci = o;
        d_.adim = KayitAdim::OKUT1;
        sahipsiz_id_ = 0;
        m = istemEkrani();
        return;
    }
    d_.adim = KayitAdim::BITTI;
    d_.ogrenci = Ogrenci();
    m = mesajYap(Renk::YESIL, LedDesen::SABIT, BipDesen::IKI_KISA, 4000, "KAYIT TAMAMLANDI", d_.ders,
                 "Yeni: " + std::to_string(d_.kaydedilen) + "  Ortak: " + std::to_string(d_.yeniden),
                 "Atlanan: " + std::to_string(d_.atlanan));
}

Mesaj KayitModu::istemEkrani() const {
    if (d_.adim == KayitAdim::BITTI)
        return mesajYap(Renk::YESIL, LedDesen::SABIT, BipDesen::SESSIZ, 0, "KAYIT TAMAMLANDI", d_.ders);
    std::string ust = "KAYIT " + d_.ders + " " + std::to_string(d_.sira + 1) + "/" + std::to_string(d_.toplam);
    std::string adim = d_.adim == KayitAdim::OKUT1   ? "Parmak okutun (1/2)"
                       : d_.adim == KayitAdim::KALDIR ? "Parmağı kaldırın"
                                                      : "Aynı parmak (2/2)";
    return mesajYap(Renk::MAVI, LedDesen::YANIP_SONME, BipDesen::SESSIZ, 0, ust, d_.ogrenci.adSoyad(),
                    d_.ogrenci.numara, adim);
}

bool KayitModu::olay(OkumaOlayi e, Mesaj& m) {
    if (!aktif()) return false;

    if (e == OkumaOlayi::KOTU_GORUNTU) {
        d_.hatali_okutma++;
        m = mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::IKI_KISA, KISA, "Görüntü alınamadı", "Parmağı kaldırıp",
                     "tekrar okutun");
        return true;
    }
    if (e == OkumaOlayi::SENSOR_HATASI) {
        m = mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, KISA, "SENSÖR HATASI", "Bağlantıyı",
                     "kontrol edin");
        return true;
    }

    switch (d_.adim) {
        case KayitAdim::OKUT1:
            if (e != OkumaOlayi::HAZIR) return false;
            {
                // Aynı parmak başka öğrenciye kayıtlı mı? (tampon 1'de arama)
                AramaSonucu a = sensor_.ara();
                Ogrenci sahip;
                sahipsiz_id_ = 0;
                if (a.kod == SensorKod::TAMAM && !veri_.sablonSahibi(a.sablon_id, sahip)) {
                    // Sensörde var ama tabloda sahibi yok (ör. dosyalar silindi): engelleme, bu numaranın üzerine yaz
                    sahipsiz_id_ = a.sablon_id;
                } else if (a.kod == SensorKod::TAMAM) {
                    const std::string& kim = sahip.numara;
                    d_.hatali_okutma++;
                    m = mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::IKI_KISA, 2500, "Bu parmak zaten",
                                 "kayıtlı:", kim, "Başka parmak deneyin");
                    return true;
                }
            }
            d_.adim = KayitAdim::KALDIR;
            m = istemEkrani();
            return true;

        case KayitAdim::KALDIR:
            if (e != OkumaOlayi::KALKTI) return false;
            d_.adim = KayitAdim::OKUT2;
            m = istemEkrani();
            return true;

        case KayitAdim::OKUT2: {
            if (e != OkumaOlayi::HAZIR) return false;
            if (sensor_.modelOlustur() != SensorKod::TAMAM) {
                d_.hatali_okutma++;
                d_.adim = KayitAdim::OKUT1;
                m = mesajYap(Renk::KIRMIZI, LedDesen::SABIT, BipDesen::IKI_KISA, 2000, "Okutmalar uyuşmadı",
                             "Baştan: aynı parmağı", "iki kez okutun");
                return true;
            }
            int id = sahipsiz_id_ > 0 ? sahipsiz_id_ : veri_.bosSablonId(sensor_.kapasite());
            if (id < 0 || sensor_.modelKaydet(id) != SensorKod::TAMAM) {
                d_.adim = KayitAdim::BITTI;
                m = mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, 3000, "SENSÖR BELLEĞİ",
                             "DOLU / YAZILAMADI", "Kayıt durdu");
                return true;
            }
            // Önce dosyalara yaz, sonra geri bildirim (öğrenci yeşili gördüyse kayıt kalıcıdır)
            Ogrenci& o = liste_[d_.sira];
            o.sablon_id = id;
            veri_.sablonEkle(o);
            veri_.ogrencileriYaz(d_.ders, liste_);
            d_.kaydedilen++;
            Ogrenci kaydedilen = o;
            d_.sira++;
            Mesaj sonraki;
            sonrakiOgrenci(sonraki);   // ekranda önce "Kaydedildi", sonra istem ekranı görünür
            m = mesajYap(Renk::YESIL, LedDesen::SABIT, BipDesen::KISA, KISA, "KAYDEDİLDİ", kaydedilen.adSoyad(),
                         kaydedilen.numara, "Şablon no: " + std::to_string(id));
            if (d_.adim == KayitAdim::BITTI) m = sonraki;   // son öğrenciyse tamamlandı mesajı
            return true;
        }
        default:
            return false;
    }
}

void KayitModu::atla(Mesaj& m) {
    if (!aktif()) return;
    d_.atlanan++;
    d_.sira++;
    sonrakiOgrenci(m);
}

void KayitModu::bitir() { d_.adim = KayitAdim::KAPALI; }

}  // namespace cekirdek
