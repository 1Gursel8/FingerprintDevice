// cihaz.cpp — mod yönetimi, ekran, olay günlüğü ve JSON komutları.
#include "cihaz.h"
#include <ArduinoJson.h>
#include "tanima.h"
#include "zaman.h"

namespace cekirdek {

static const size_t OLAY_SINIRI = 120;   // RAM'de tutulan son olay sayısı (ESP32 belleği için sınırlı)

const char* modAdi(Mod m) {
    switch (m) {
        case Mod::BEKLEME: return "BEKLEME";
        case Mod::KAYIT: return "KAYIT";
        case Mod::DERS: return "DERS";
        case Mod::SINAV: return "SINAV";
    }
    return "?";
}

static bool ayniEkran(const Mesaj& a, const Mesaj& b) {
    for (int i = 0; i < 4; i++) if (a.satir[i] != b.satir[i]) return false;
    return a.buyuk == b.buyuk && a.renk == b.renk && a.led == b.led && a.bip == b.bip && a.sure_ms == b.sure_ms;
}

Cihaz::Cihaz(ISensor& sensor, IGeriBildirim& gb, IDepo& depo)
    : sensor_(sensor), gb_(gb), veri_(depo), okuyucu_(sensor), kayit_(sensor, veri_), depo_(depo),
      yoklama_(veri_, depo), sinav_(veri_, depo) {}

void Cihaz::baslat(uint32_t ms, int64_t simdi) {
    sensor_ok_ = sensor_.baslat();
    son_sensor_deneme_ = ms;
    acilis_ = tohum_ ? tohum_() : (uint32_t)(simdi ^ (ms * 2654435761u));
    olayEkle({0, 0, "SISTEM", "", "", "", sensor_ok_ ? "BASLADI" : "SENSOR_YOK", "", ""}, simdi);
    // Yeniden başlatma: açık oturum varsa kaldığı yerden devam
    std::string icerik;
    JsonDocument d;
    if (depo_.oku("/oturum.json", icerik) && !deserializeJson(d, icerik)) {
        std::string tur = d["tur"] | "";
        std::string ders = d["ders"] | "";
        int64_t bas = d["baslangic"] | (int64_t)0;
        if (tur == "DERS" && yoklama_.devamEt(ders, bas, d["bitis"] | (int64_t)0, d["cikis_acilis"] | (int64_t)0,
                                              d["kapanis"] | (int64_t)0)) {
            mod_ = Mod::DERS;
            son_oturum_ = "DERS";
            olayEkle({0, 0, "SISTEM", ders, "", "", "OTURUM_DEVAM", "", "DERS"}, simdi);
        }
        Salon salon{d["satir"] | 6, d["sutun"] | 8};
        if (tur == "SINAV" && sinav_.devamEt(ders, bas, salon)) {
            mod_ = Mod::SINAV;
            son_oturum_ = "SINAV";
            olayEkle({0, 0, "SISTEM", ders, "", "", "OTURUM_DEVAM", "", "SINAV"}, simdi);
        }
    }
    goster(beklemeEkrani(simdi), ms);
}

void Cihaz::oturumKaydet() {
    JsonDocument d;
    d["tur"] = modAdi(mod_);
    if (mod_ == Mod::DERS) {
        d["ders"] = yoklama_.ders(); d["baslangic"] = yoklama_.baslangic(); d["bitis"] = yoklama_.bitis();
        d["cikis_acilis"] = yoklama_.cikisAcilis(); d["kapanis"] = yoklama_.kapanis();
    }
    if (mod_ == Mod::SINAV) {
        d["ders"] = sinav_.ders(); d["baslangic"] = sinav_.baslangic();
        d["satir"] = sinav_.salon().satir; d["sutun"] = sinav_.salon().sutun;
    }
    std::string s;
    serializeJson(d, s);
    depo_.yaz("/oturum.json", s);
}

// Açık ders/sınav oturumunu kapatır: gelmeyenler işlenir, dosyalar son haline getirilir
void Cihaz::oturumKapat(int64_t simdi, const char* neden) {
    if (mod_ == Mod::DERS) {
        yoklama_.kapat();
        olayEkle({0, 0, "SISTEM", yoklama_.ders(), "", "", "YOKLAMA_KAPANDI", "",
                  std::string(neden) + "; geldi " + std::to_string(yoklama_.sayi(YoklamaDurumu::GELDI)) + ", geç " +
                      std::to_string(yoklama_.sayi(YoklamaDurumu::GEC_GELDI)) + ", gelmedi " +
                      std::to_string(yoklama_.sayi(YoklamaDurumu::GELMEDI)) + ", yalnız çıkış " +
                      std::to_string(yoklama_.sayi(YoklamaDurumu::YALNIZ_CIKIS)) + ", çıkış okutan " +
                      std::to_string(yoklama_.cikanSayisi())}, simdi);
    }
    if (mod_ == Mod::SINAV) {
        sinav_.kapat();
        olayEkle({0, 0, "SISTEM", sinav_.ders(), "", "", "SINAV_KAPANDI", "",
                  std::string(neden) + "; girdi " + std::to_string(sinav_.sayi(SinavDurumu::GIRDI)) + ", gelmedi " +
                      std::to_string(sinav_.sayi(SinavDurumu::GELMEDI))}, simdi);
    }
    mod_ = Mod::BEKLEME;
    depo_.sil("/oturum.json");
}

void Cihaz::goster(const Mesaj& m, uint32_t ms) {
    ekran_ = m;
    ekran_ms_ = ms;
    gb_.goster(m, ms);
}

void Cihaz::olayEkle(Olay o, int64_t simdi) {
    o.no = ++son_olay_no_;
    o.zaman = simdi;
    olaylar_.push_back(o);
    if (olaylar_.size() > OLAY_SINIRI) olaylar_.pop_front();
}

// Bekleme ekranı; saat geçersizse son satırda uyarı ve sarı LED (site de uyarır)
Mesaj Cihaz::beklemeEkrani(int64_t simdi) {
    Mesaj m = beklemeEkraniModu(simdi);
    if (sensor_ok_ && !saatGecerli(simdi)) {
        m.satir[3] = "SAATİ EŞİTLEYİN";
        m.renk = Renk::SARI;
    }
    return m;
}

// Moda göre bekleme ekranı (süresiz)
Mesaj Cihaz::beklemeEkraniModu(int64_t simdi) {
    if (!sensor_ok_)
        return mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::SESSIZ, 0, "SENSÖR YOK",
                        "AS608 bağlantısını", "kontrol edin", saatMetni(simdi));
    if (mod_ == Mod::KAYIT) return kayit_.istemEkrani();
    if (mod_ == Mod::DERS) {
        int64_t gecen = simdi - yoklama_.baslangic();
        int toplam = (int)yoklama_.tablo().size();
        int gelen = yoklama_.sayi(YoklamaDurumu::GELDI) + yoklama_.sayi(YoklamaDurumu::GEC_GELDI);
        std::string asama = gecen < -YOKLAMA_ONCE_DK * 60
                                ? "Açılış " + saatMetni(yoklama_.baslangic() - YOKLAMA_ONCE_DK * 60)
                            : gecen < GELDI_SINIRI_DK * 60
                                ? "Geldi: " + std::to_string((GELDI_SINIRI_DK * 60 - gecen + 59) / 60) + " dk"
                            : gecen < GEC_SINIRI_DK * 60
                                ? "Geç: " + std::to_string((GEC_SINIRI_DK * 60 - gecen + 59) / 60) + " dk kaldı"
                            : yoklama_.cikisAcik(simdi)
                                ? "ÇIKIŞ: " + std::to_string((yoklama_.kapanis() - simdi + 59) / 60) + " dk (" +
                                      std::to_string(yoklama_.cikanSayisi()) + ")"
                                : "Çıkış " + saatMetni(yoklama_.cikisAcilis()) + "'de";
        return mesajYap(Renk::SONUK_MAVI, LedDesen::SABIT, BipDesen::SESSIZ, 0, "YOKLAMA " + yoklama_.ders(),
                        "Gelen " + std::to_string(gelen) + "/" + std::to_string(toplam) + " Geç " +
                            std::to_string(yoklama_.sayi(YoklamaDurumu::GEC_GELDI)),
                        asama, saatMetni(simdi));
    }
    if (mod_ == Mod::SINAV) {
        int64_t gecen = simdi - sinav_.baslangic();
        std::string asama = gecen < -SINAV_ONCE_DK * 60
                                ? "Giriş " + saatMetni(sinav_.baslangic() - SINAV_ONCE_DK * 60) + "'de"
                                : "Giriş: " + std::to_string((SINAV_SONRA_DK * 60 - gecen + 59) / 60) + " dk kaldı";
        return mesajYap(Renk::SONUK_MAVI, LedDesen::SABIT, BipDesen::SESSIZ, 0, "SINAV " + sinav_.ders(),
                        "Giren " + std::to_string(sinav_.sayi(SinavDurumu::GIRDI)) + "/" +
                            std::to_string(sinav_.tablo().size()),
                        asama, saatMetni(simdi));
    }
    return mesajYap(Renk::SONUK_MAVI, LedDesen::SABIT, BipDesen::SESSIZ, 0, "HAZIR", "Mod: bekleme",
                    "Parmak okutun", saatMetni(simdi));
}

void Cihaz::adim(uint32_t ms, int64_t simdi) {
    // Sınav girişi başlangıçtan 5 dk sonra kendiliğinden kapanır
    if (mod_ == Mod::SINAV && sinav_.suresiDoldu(simdi)) {
        oturumKapat(simdi, "süre doldu");
        goster(mesajYap(Renk::MAVI, LedDesen::SABIT, BipDesen::IKI_KISA, 3000, "SINAV GİRİŞİ", "KAPANDI",
                        sinav_.ders() + " Gelmeyen: " + std::to_string(sinav_.sayi(SinavDurumu::GELMEDI))), ms);
    }
    // 30. dakikada yalnız GİRİŞ kapanır; oturum çıkış okutmaları için açık kalır
    if (mod_ == Mod::DERS && yoklama_.girisiKapat(simdi))
        olayEkle({0, 0, "SISTEM", yoklama_.ders(), "", "", "GIRIS_KAPANDI", "",
                  "gelmeyen " + std::to_string(yoklama_.sayi(YoklamaDurumu::GELMEDI)) + "; çıkış " +
                      saatMetni(yoklama_.cikisAcilis()) + "-" + saatMetni(yoklama_.kapanis())}, simdi);
    // Ders yoklaması bitişten 10 dk (erken bitirildiyse 15 dk) sonra kendiliğinden kapanır
    if (mod_ == Mod::DERS && yoklama_.suresiDoldu(simdi)) {
        oturumKapat(simdi, "süre doldu");
        goster(mesajYap(Renk::MAVI, LedDesen::SABIT, BipDesen::IKI_KISA, 3000, "YOKLAMA KAPANDI", yoklama_.ders(),
                        "Gelmeyen: " + std::to_string(yoklama_.sayi(YoklamaDurumu::GELMEDI)),
                        "Çıkış okutan: " + std::to_string(yoklama_.cikanSayisi())), ms);
    }
    // Sensör yoksa 5 sn'de bir yeniden dene
    if (!sensor_ok_) {
        if (ms - son_sensor_deneme_ >= 5000) {
            son_sensor_deneme_ = ms;
            sensor_ok_ = sensor_.baslat();
            if (sensor_ok_) goster(beklemeEkrani(simdi), ms);
        }
        gb_.guncelle(ms);
        return;
    }

    int tampon = (mod_ == Mod::KAYIT) ? kayit_.istenenTampon() : 1;
    OkumaOlayi e = okuyucu_.adim(ms, tampon);
    if (e == OkumaOlayi::SENSOR_HATASI) {
        sensor_ok_ = false;
        olayEkle({0, 0, "SISTEM", "", "", "", "SENSOR_HATASI", "", ""}, simdi);
        goster(beklemeEkrani(simdi), ms);
    } else if (e != OkumaOlayi::YOK) {
        okumaOlayi(e, ms, simdi);
    }

    // Kısa mesajın süresi dolduysa bekleme ekranına dön; bekleme ekranı değiştiyse (saat, adım) yeniden çiz
    if (ekran_.sure_ms == 0 || ms - ekran_ms_ >= ekran_.sure_ms) {
        Mesaj b = beklemeEkrani(simdi);
        if (!ayniEkran(b, ekran_)) goster(b, ms);
    }
    gb_.guncelle(ms);
}

void Cihaz::okumaOlayi(OkumaOlayi e, uint32_t ms, int64_t simdi) {
    Mesaj m;
    if (mod_ == Mod::KAYIT) {
        KayitDurumu once = kayit_.durum();
        if (kayit_.olay(e, m)) goster(m, ms);
        const KayitDurumu& d = kayit_.durum();
        if (d.kaydedilen > once.kaydedilen)
            olayEkle({0, 0, "KAYIT", d.ders, once.ogrenci.numara, once.ogrenci.adSoyad(), "KAYDEDILDI", "",
                      "sablon " + std::to_string(veri_.numaraninSablonu(once.ogrenci.numara))}, simdi);
        else if (d.hatali_okutma > once.hatali_okutma)
            olayEkle({0, 0, "KAYIT", d.ders, once.ogrenci.numara, once.ogrenci.adSoyad(), "HATALI_OKUTMA", "",
                      m.satir[0]}, simdi);
        if (d.adim == KayitAdim::BITTI && once.adim != KayitAdim::BITTI)
            olayEkle({0, 0, "KAYIT", d.ders, "", "", "TAMAMLANDI", "", m.satir[2]}, simdi);
        return;
    }
    if (e == OkumaOlayi::KOTU_GORUNTU) {
        goster(mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::IKI_KISA, 1500, "Görüntü alınamadı",
                        "Parmağı kaldırıp", "tekrar okutun"), ms);
        return;
    }
    if (e != OkumaOlayi::HAZIR) return;
    // Hafızadaki parmak izleriyle karşılaştır (Adım 3)
    TanimaSonucu t = tani(sensor_, veri_);
    if (mod_ == Mod::DERS) { dersOkutmasi(t, ms, simdi); return; }
    if (mod_ == Mod::SINAV) { sinavOkutmasi(t, ms, simdi); return; }
    olayEkle({0, 0, "TANIMA", "", t.ogrenci.numara, t.ogrenci.adSoyad(), tanimaKodAdi(t.kod), "",
              t.sablon_id > 0 ? "sablon " + std::to_string(t.sablon_id) + " skor " + std::to_string(t.skor) : ""},
             simdi);
    goster(tanimaMesaji(t, saatMetni(simdi)), ms);
}

// Ders yoklaması okutması: tanınan öğrenci → kural kararı → (dosya yazıldıktan sonra) geri bildirim
void Cihaz::dersOkutmasi(const TanimaSonucu& t, uint32_t ms, int64_t simdi) {
    const std::string saat = saatMetni(simdi);
    if (t.kod != TanimaKod::TANINDI) {
        olayEkle({0, 0, "YOKLAMA", yoklama_.ders(), "", "", tanimaKodAdi(t.kod), "", ""}, simdi);
        goster(tanimaMesaji(t, saat), ms);
        return;
    }
    YoklamaSatiri satir;
    OkutmaKarari k = yoklama_.okutma(t.ogrenci.numara, simdi, satir);
    const Ogrenci& o = t.ogrenci;
    Mesaj m;
    std::string durum;
    switch (k) {
        case OkutmaKarari::GELDI:
            durum = "GELDI";
            m = mesajYap(Renk::YESIL, LedDesen::SABIT, BipDesen::SESSIZ, 2500, o.adSoyad(), o.numara, "GELDİ", saat);
            break;
        case OkutmaKarari::GEC_GELDI:
            durum = "GEC_GELDI";
            m = mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::IKI_KISA, 2500, o.adSoyad(), o.numara,
                         "GEÇ GELDİ (0,5)", saat);
            break;
        case OkutmaKarari::ZATEN_VAR:
            durum = "ZATEN_VAR";
            m = mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::SESSIZ, 2000, o.adSoyad(), "Zaten kayıtlı:",
                         std::string(yoklamaDurumMetni(satir.durum)) + " " + saatMetni(satir.zaman),
                         simdi < yoklama_.cikisAcilis() ? "Çıkış " + saatMetni(yoklama_.cikisAcilis()) + "'de" : saat);
            break;
        case OkutmaKarari::CIKIS_ALINDI:
            durum = "CIKIS_ALINDI";
            m = mesajYap(Renk::YESIL, LedDesen::SABIT, BipDesen::SESSIZ, 2500, o.adSoyad(), o.numara, "ÇIKIŞ ALINDI",
                         saat);
            break;
        case OkutmaKarari::ZATEN_CIKTI:
            durum = "ZATEN_CIKTI";
            m = mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::SESSIZ, 2000, o.adSoyad(), "Çıkışınız zaten",
                         "alındı " + saatMetni(satir.cikis), saat);
            break;
        case OkutmaKarari::YALNIZ_CIKIS:
            durum = "YALNIZ_CIKIS";
            m = mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::IKI_KISA, 2500, o.adSoyad(), "Girişiniz yok",
                         "YALNIZ ÇIKIŞ (0,5)", saat);
            break;
        case OkutmaKarari::KAPALI:
            durum = "KAPALI";
            m = mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, 2500, o.adSoyad(), "Giriş kapandı",
                         simdi < yoklama_.cikisAcilis() ? "Çıkış " + saatMetni(yoklama_.cikisAcilis()) + "'de" : "", saat);
            break;
        case OkutmaKarari::HENUZ_ACILMADI:
            durum = "HENUZ_ACILMADI";
            m = mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::IKI_KISA, 2500, o.adSoyad(), "Yoklama",
                         saatMetni(yoklama_.baslangic() - YOKLAMA_ONCE_DK * 60) + "'de açılır", saat);
            break;
        case OkutmaKarari::DERSTE_YOK:
            durum = "DERSTE_YOK";
            m = mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, 2500, o.adSoyad(),
                         "Bu derse kayıtlı", "değilsiniz", saat);
            break;
    }
    olayEkle({0, 0, "YOKLAMA", yoklama_.ders(), o.numara, o.adSoyad(), durum, "", ""}, simdi);
    goster(m, ms);
}

// Sınav okutması: tanınan öğrenci → pencere kontrolü → plandaki koltuk (büyük punto)
void Cihaz::sinavOkutmasi(const TanimaSonucu& t, uint32_t ms, int64_t simdi) {
    const std::string saat = saatMetni(simdi);
    if (t.kod != TanimaKod::TANINDI) {
        olayEkle({0, 0, "SINAV", sinav_.ders(), "", "", tanimaKodAdi(t.kod), "", ""}, simdi);
        goster(tanimaMesaji(t, saat), ms);
        return;
    }
    SinavSatiri satir;
    SinavKarari k = sinav_.okutma(t.ogrenci.numara, simdi, satir);
    const Ogrenci& o = t.ogrenci;
    std::string koltuk = satir.koltuk >= 0 ? koltukAdi(satir.koltuk, sinav_.salon()) : "";
    Mesaj m;
    switch (k) {
        case SinavKarari::GIRDI:
            m = mesajYap(Renk::YESIL, LedDesen::SABIT, BipDesen::SESSIZ, 4000, o.adSoyad(), o.numara + "  Koltuk:");
            m.buyuk = koltuk;
            break;
        case SinavKarari::ZATEN_VAR:
            m = mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::SESSIZ, 4000, o.adSoyad(), "Zaten girdiniz:");
            m.buyuk = koltuk;
            break;
        case SinavKarari::HENUZ_ACILMADI:
            m = mesajYap(Renk::SARI, LedDesen::SABIT, BipDesen::IKI_KISA, 2500, o.adSoyad(), "Sınav girişi",
                         saatMetni(sinav_.baslangic() - SINAV_ONCE_DK * 60) + "'de açılır", saat);
            break;
        case SinavKarari::KAPALI:
            m = mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, 2500, o.adSoyad(), "Sınav girişi",
                         "kapandı", saat);
            break;
        case SinavKarari::DERSTE_YOK:
            m = mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, 2500, o.adSoyad(),
                         "Bu derse kayıtlı", "değilsiniz", saat);
            break;
        case SinavKarari::SALON_DOLU:
            m = mesajYap(Renk::KIRMIZI, LedDesen::YANIP_SONME, BipDesen::ALARM, 2500, o.adSoyad(), "Salon dolu",
                         "Gözetmene başvurun", saat);
            break;
    }
    olayEkle({0, 0, "SINAV", sinav_.ders(), o.numara, o.adSoyad(), sinavKarariKodu(k), koltuk, ""}, simdi);
    goster(m, ms);
}

void Cihaz::buton(int no, uint32_t ms, int64_t simdi) {
    if (no == 1) {
        goster(mesajYap(Renk::MAVI, LedDesen::SABIT, BipDesen::SESSIZ, 3000, "Wi-Fi: " + wifi_, "IP: " + ip_,
                        std::string("Mod: ") + modAdi(mod_), "Şablon: " + std::to_string(veri_.sablonlar().size())),
               ms);
    } else if (no == 2 && mod_ == Mod::KAYIT && kayit_.aktif()) {
        komut("{\"komut\":\"kayit_atla\"}", ms, simdi);
    }
}

// ---------------- JSON komutları ----------------
static std::string cevap(bool ok, const std::string& mesaj) {
    JsonDocument d;
    d["ok"] = ok;
    d["mesaj"] = mesaj;
    std::string s;
    serializeJson(d, s);
    return s;
}

std::string Cihaz::komut(const std::string& json, uint32_t ms, int64_t simdi) {
    JsonDocument d;
    if (deserializeJson(d, json)) return cevap(false, "JSON hatalı");
    std::string k = d["komut"] | "";

    if (k == "ders_ekle") {
        Ders ders{d["kod"] | "", d["ad"] | ""};
        std::vector<Ogrenci> liste;
        for (JsonObject o : d["ogrenciler"].as<JsonArray>())
            liste.push_back({0, o["numara"] | "", o["ad"] | "", o["soyad"] | ""});
        if (mod_ != Mod::BEKLEME) return cevap(false, std::string("Önce açık modu bitirin: ") + modAdi(mod_));
        std::vector<std::string> uyarilar;
        int n = veri_.dersEkle(ders, liste, &uyarilar);
        if (n < 0) return cevap(false, "Ders eklenemedi");
        const std::string kod = dersKoduYap(ders.kod.empty() ? ders.ad : ders.kod);
        olayEkle({0, 0, "SISTEM", kod, "", "", "DERS_EKLENDI", "", std::to_string(n) + " öğrenci"}, simdi);
        JsonDocument y;
        y["ok"] = true;
        y["mesaj"] = kod + ": " + std::to_string(n) + " öğrenci";
        JsonArray u = y["uyarilar"].to<JsonArray>();
        for (auto& x : uyarilar) u.add(x);
        std::string s;
        serializeJson(y, s);
        return s;
    }
    if (k == "kayit_baslat") {
        if (mod_ != Mod::BEKLEME) return cevap(false, std::string("Önce açık modu bitirin: ") + modAdi(mod_));
        Mesaj m;
        std::string ders = d["ders"] | "";
        if (!kayit_.baslat(ders, m)) return cevap(false, "Ders bulunamadı: " + ders);
        mod_ = Mod::KAYIT;
        okuyucu_.sifirla();
        olayEkle({0, 0, "SISTEM", ders, "", "", "KAYIT_BASLADI", "", ""}, simdi);
        goster(m, ms);
        return cevap(true, "Kayıt modu: " + ders);
    }
    if (k == "kayit_atla") {
        if (mod_ != Mod::KAYIT || !kayit_.aktif()) return cevap(false, "Kayıt modu açık değil");
        std::string atlanan = kayit_.durum().ogrenci.numara;
        Mesaj m;
        kayit_.atla(m);
        olayEkle({0, 0, "KAYIT", kayit_.durum().ders, atlanan, "", "ATLANDI", "", ""}, simdi);
        goster(m, ms);
        return cevap(true, "Atlandı: " + atlanan);
    }
    if (k == "kayit_bitir") {
        if (mod_ != Mod::KAYIT) return cevap(false, "Kayıt modu açık değil");
        kayit_.bitir();
        mod_ = Mod::BEKLEME;
        olayEkle({0, 0, "SISTEM", "", "", "", "KAYIT_BITTI", "", ""}, simdi);
        goster(beklemeEkrani(simdi), ms);
        return cevap(true, "Kayıt modu kapandı");
    }
    if (k == "yoklama_baslat") {
        if (mod_ != Mod::BEKLEME) return cevap(false, std::string("Önce açık modu bitirin: ") + modAdi(mod_));
        std::string ders = d["ders"] | "";
        std::string bas_metin = d["baslangic"] | "";
        int64_t bas = simdi;
        if (!bas_metin.empty() && !metindenEpoch(bas_metin, bas))
            return cevap(false, "Başlangıç biçimi: YYYY-AA-GG SS:DD");
        if (!saatGecerli(simdi)) return cevap(false, "Cihaz saati geçersiz: önce saati eşitleyin");
        Ders dd;
        if (!veri_.dersBul(ders, dd)) return cevap(false, "Ders bulunamadı: " + ders);
        if (bas - simdi > ILERI_BASLATMA_DK * 60)
            return cevap(false, "Başlangıç en fazla " + std::to_string(ILERI_BASLATMA_DK) + " dk sonrası olabilir (cihaz saati " +
                                    saatMetni(simdi) + ")");
        if (simdi - bas >= GEC_SINIRI_DK * 60)
            return cevap(false, "Bu başlangıç için giriş süresi (30 dk) dolmuş (cihaz saati " + saatMetni(simdi) + ")");
        int sure = d["sure_dk"] | MIN_DERS_DK;
        if (sure < MIN_DERS_DK || sure > MAX_DERS_DK)
            return cevap(false, "Başlangıç ile çıkış saati arası " + std::to_string(MIN_DERS_DK) + "–" +
                                    std::to_string(MAX_DERS_DK) + " dk olmalı (girilen: " + std::to_string(sure) + " dk)");
        if (depo_.var("/" + ders + "/yoklama_" + dosyaDamgasi(bas) + ".csv"))
            return cevap(false, "Bu ders için " + saatMetni(bas) + " başlangıçlı yoklama zaten alınmış; başka bir saat seçin");
        if (!yoklama_.baslat(ders, bas, sure)) return cevap(false, "Ders bulunamadı: " + ders);
        mod_ = Mod::DERS;
        son_oturum_ = "DERS";
        okuyucu_.sifirla();
        oturumKaydet();
        olayEkle({0, 0, "SISTEM", ders, "", "", "YOKLAMA_BASLADI", "",
                  tarihSaatMetni(bas) + "; süre " + std::to_string(sure) + " dk"}, simdi);
        goster(beklemeEkrani(simdi), ms);
        return cevap(true, "Yoklama: " + ders + " " + tarihSaatMetni(bas).substr(0, 16) + ", " +
                               std::to_string(sure) + " dk (çıkış " + saatMetni(yoklama_.cikisAcilis()) + "–" +
                               saatMetni(yoklama_.kapanis()) + ")");
    }
    if (k == "ders_erken_bitir") {
        if (mod_ != Mod::DERS) return cevap(false, "Açık ders yok");
        switch (yoklama_.erkenBitir(simdi)) {
            case ErkenBitirme::ZATEN_BITTI:
                return cevap(false, "Ders zaten bitti; çıkış okutması " + saatMetni(yoklama_.kapanis()) + "'e kadar açık");
            case ErkenBitirme::SURE_DOLMADI:
                return cevap(false, "Ders, giriş kapanmadan (" + std::to_string(ERKEN_BITIRME_DK) +
                                        ". dk) bitirilemez; en erken " +
                                        saatMetni(yoklama_.baslangic() + ERKEN_BITIRME_DK * 60) + "'de bitirilebilir");
            case ErkenBitirme::TAMAM: break;
        }
        oturumKaydet();   // yeni bitiş ve çıkış penceresi: elektrik kesilse de korunur
        olayEkle({0, 0, "SISTEM", yoklama_.ders(), "", "", "DERS_ERKEN_BITTI", "",
                  "çıkış " + saatMetni(yoklama_.kapanis()) + "'e kadar"}, simdi);
        goster(mesajYap(Renk::MAVI, LedDesen::SABIT, BipDesen::IKI_KISA, 3000, "DERS BİTTİ", yoklama_.ders(),
                        "Çıkış okutun", saatMetni(yoklama_.kapanis()) + "'e kadar"), ms);
        return cevap(true, "Ders bitirildi; çıkış okutması " + std::to_string(ERKEN_CIKIS_DK) + " dk (" +
                               saatMetni(yoklama_.kapanis()) + "'e kadar) açık");
    }
    if (k == "sinav_baslat") {
        if (mod_ != Mod::BEKLEME) return cevap(false, std::string("Önce açık modu bitirin: ") + modAdi(mod_));
        std::string ders = d["ders"] | "";
        std::string bas_metin = d["baslangic"] | "";
        Salon salon{d["satir"] | 0, d["sutun"] | 0};
        if (salon.satir < 1 || salon.satir > 26 || salon.sutun < 1 || salon.sutun > 30)
            return cevap(false, "Salon: satır 1–26, sütun 1–30 olmalı");
        int64_t bas = simdi;
        if (!bas_metin.empty() && !metindenEpoch(bas_metin, bas))
            return cevap(false, "Başlangıç biçimi: YYYY-AA-GG SS:DD");
        if (!saatGecerli(simdi)) return cevap(false, "Cihaz saati geçersiz: önce saati eşitleyin");
        Ders dd;
        if (!veri_.dersBul(ders, dd)) return cevap(false, "Ders bulunamadı: " + ders);
        if (bas - simdi > ILERI_BASLATMA_DK * 60)
            return cevap(false, "Başlangıç en fazla " + std::to_string(ILERI_BASLATMA_DK) + " dk sonrası olabilir (cihaz saati " +
                                    saatMetni(simdi) + ")");
        if (simdi - bas >= SINAV_SONRA_DK * 60)
            return cevap(false, "Bu başlangıç için sınav girişi (+5 dk) dolmuş (cihaz saati " + saatMetni(simdi) + ")");
        if (depo_.var("/" + ders + "/sinav_" + dosyaDamgasi(bas) + ".csv"))
            return cevap(false, "Bu ders için " + saatMetni(bas) + " başlangıçlı sınav zaten yapılmış; başka bir saat seçin");
        int ogrenci = (int)veri_.ogrenciler(ders).size();
        if (ogrenci > salon.koltukSayisi())
            return cevap(false, "Koltuk yetersiz: " + std::to_string(ogrenci) + " öğrenci, " +
                                    std::to_string(salon.koltukSayisi()) + " koltuk. Salonu büyütün");
        uint32_t tohum = tohum_ ? tohum_() : (uint32_t)(simdi ^ (ms * 2654435761u));
        if (!sinav_.baslat(ders, bas, salon, tohum)) return cevap(false, "Ders bulunamadı: " + ders);
        mod_ = Mod::SINAV;
        son_oturum_ = "SINAV";
        okuyucu_.sifirla();
        oturumKaydet();
        olayEkle({0, 0, "SISTEM", ders, "", "", "SINAV_BASLADI", "",
                  tarihSaatMetni(bas) + "; salon " + std::to_string(salon.satir) + "x" + std::to_string(salon.sutun) +
                      "; plan çakışması " + std::to_string(sinav_.planCakismasi())}, simdi);
        goster(beklemeEkrani(simdi), ms);
        return cevap(true, "Sınav: " + ders + " " + tarihSaatMetni(bas).substr(0, 16) + ", plan çakışması " +
                               std::to_string(sinav_.planCakismasi()));
    }
    if (k == "oturum_bitir") {
        if (mod_ != Mod::DERS && mod_ != Mod::SINAV) return cevap(false, "Açık ders/sınav oturumu yok");
        oturumKapat(simdi, "elle bitirildi");
        goster(beklemeEkrani(simdi), ms);
        return cevap(true, "Oturum kapandı");
    }
    if (k == "ogrenci_sil" || k == "ders_sil" || k == "sensor_temizle") {
        if (mod_ != Mod::BEKLEME) return cevap(false, std::string("Önce açık modu bitirin: ") + modAdi(mod_));
        std::string ders = d["ders"] | "";
        std::vector<int> silinecek;
        std::string mesaj;
        if (k == "ogrenci_sil") {
            std::string numara = d["numara"] | "";
            int id = -1;
            if (!veri_.ogrenciSil(ders, numara, id)) return cevap(false, "Öğrenci bulunamadı: " + numara);
            if (id > 0) silinecek.push_back(id);
            mesaj = numara + " " + ders + " dersinden çıkarıldı";
        } else if (k == "ders_sil") {
            if (!veri_.dersSil(ders, silinecek)) return cevap(false, "Ders bulunamadı: " + ders);
            mesaj = ders + " silindi (yoklama/sınav dosyaları korundu)";
        } else {
            std::string onay = d["onay"] | "";
            if (onay != "EVET") return cevap(false, "Onay için \"onay\":\"EVET\" gerekli");
            if (sensor_.tumunuSil() != SensorKod::TAMAM) return cevap(false, "Sensör temizlenemedi");
            veri_.tumSablonlariTemizle();
            mesaj = "Sensördeki tüm parmak izleri silindi";
        }
        for (int id : silinecek) sensor_.sablonSil(id);   // artık hiçbir derste olmayanların şablonu
        if (!silinecek.empty()) mesaj += "; " + std::to_string(silinecek.size()) + " parmak izi silindi";
        olayEkle({0, 0, "SISTEM", ders, d["numara"] | "", "", k == "ogrenci_sil" ? "OGRENCI_SILINDI"
                                                         : k == "ders_sil" ? "DERS_SILINDI" : "SENSOR_TEMIZLENDI",
                  "", mesaj}, simdi);
        goster(beklemeEkrani(simdi), ms);
        return cevap(true, mesaj);
    }
    if (k == "saat_ayarla") {
        int64_t yeni = 0;
        std::string z = d["zaman"] | "";
        if (!metindenEpoch(z, yeni)) return cevap(false, "Saat biçimi: YYYY-AA-GG SS:DD[:ss]");
        if (saat_ayar_) saat_ayar_(yeni);
        olayEkle({0, 0, "SISTEM", "", "", "", "SAAT_AYARLANDI", "", tarihSaatMetni(yeni)}, yeni);
        return cevap(true, "Saat: " + tarihSaatMetni(yeni));
    }
    return cevap(false, "Bilinmeyen komut: " + k);
}

}  // namespace cekirdek
