// api.cpp — HTTP isteklerini cihaz durumuna / komutlarına çevirir (ArduinoJson 7).
#include "api.h"
#include <ArduinoJson.h>
#include <cstdlib>
#include "desen.h"
#include "zaman.h"

namespace cekirdek {

static const char* renkKodu(Renk r) {
    switch (r) {
        case Renk::YESIL: return "YESIL";
        case Renk::KIRMIZI: return "KIRMIZI";
        case Renk::MAVI: return "MAVI";
        case Renk::SARI: return "SARI";
        case Renk::SONUK_MAVI: return "SONUK_MAVI";
        default: return "KAPALI";
    }
}

static ApiYanit jsonYanit(const JsonDocument& d, int kod = 200) {
    ApiYanit y;
    y.kod = kod;
    serializeJson(d, y.govde);
    return y;
}

static ApiYanit hata(int kod, const std::string& mesaj) {
    JsonDocument d;
    d["ok"] = false;
    d["mesaj"] = mesaj;
    return jsonYanit(d, kod);
}

static std::string sorguDegeri(const std::map<std::string, std::string>& s, const char* ad) {
    auto it = s.find(ad);
    return it == s.end() ? "" : it->second;
}

// --- uçlar ---
static ApiYanit durum(Cihaz& c, uint32_t ms, int64_t simdi) {
    JsonDocument d;
    d["saat"] = tarihSaatMetni(simdi);
    d["saat_gecerli"] = Cihaz::saatGecerli(simdi);
    d["acilis"] = c.acilis();
    d["mod"] = modAdi(c.mod());
    d["sensor"] = c.sensorOk();
    d["sablon"] = (int)c.veri().sablonlar().size();
    d["son_olay"] = c.sonOlayNo();
    JsonObject e = d["ekran"].to<JsonObject>();
    const Mesaj& m = c.ekran();
    JsonArray sat = e["satirlar"].to<JsonArray>();
    for (auto& s : m.satir) sat.add(s);
    e["buyuk"] = m.buyuk;
    e["renk"] = renkKodu(m.renk);
    e["led_yanip_sonme"] = m.led == LedDesen::YANIP_SONME;
    CikisDurumu cd = desenDurumu(m, ms - c.ekranBaslangic());
    e["led_yanik"] = cd.r || cd.g || cd.b;
    e["buzzer"] = cd.buzzer;
    if (c.mod() == Mod::KAYIT) {
        const KayitDurumu& k = c.kayit().durum();
        JsonObject x = d["kayit"].to<JsonObject>();
        x["ders"] = k.ders;
        x["sira"] = k.sira + 1;
        x["toplam"] = k.toplam;
        x["adim"] = kayitAdimAdi(k.adim);
        x["numara"] = k.ogrenci.numara;
        x["ad_soyad"] = k.ogrenci.adSoyad();
        x["kaydedilen"] = k.kaydedilen;
        x["ortak"] = k.yeniden;
        x["atlanan"] = k.atlanan;
    }
    if (c.mod() == Mod::DERS) {
        DersYoklama& y = c.yoklama();
        JsonObject o = d["oturum"].to<JsonObject>();
        o["tur"] = "DERS";
        o["ders"] = y.ders();
        o["baslangic"] = tarihSaatMetni(y.baslangic());
        o["gecen_sn"] = simdi - y.baslangic();
        o["bitis"] = tarihSaatMetni(y.bitis());
        o["sure_dk"] = (int)((y.bitis() - y.baslangic()) / 60);
        o["giris_kapanis_sn"] = GEC_SINIRI_DK * 60;                  // hepsi başlangıca göre saniye
        o["cikis_acilis_sn"] = y.cikisAcilis() - y.baslangic();
        o["bitis_sn"] = y.bitis() - y.baslangic();
        o["kapanis_sn"] = y.kapanis() - y.baslangic();
        o["erken_bitir_sn"] = ERKEN_BITIRME_DK * 60;
        o["cikis_acik"] = y.cikisAcik(simdi);
        o["cikan"] = y.cikanSayisi();
        o["toplam"] = (int)y.tablo().size();
        o["geldi"] = y.sayi(YoklamaDurumu::GELDI);
        o["gec_geldi"] = y.sayi(YoklamaDurumu::GEC_GELDI);
        o["bekleniyor"] = y.sayi(YoklamaDurumu::BEKLENIYOR);
        o["yalniz_cikis"] = y.sayi(YoklamaDurumu::YALNIZ_CIKIS);
    }
    if (c.mod() == Mod::SINAV) {
        SinavModu& s = c.sinav();
        JsonObject o = d["oturum"].to<JsonObject>();
        o["tur"] = "SINAV";
        o["ders"] = s.ders();
        o["baslangic"] = tarihSaatMetni(s.baslangic());
        o["gecen_sn"] = simdi - s.baslangic();
        o["acilis_sn"] = -SINAV_ONCE_DK * 60;
        o["kapanis_sn"] = SINAV_SONRA_DK * 60;
        o["toplam"] = (int)s.tablo().size();
        o["girdi"] = s.sayi(SinavDurumu::GIRDI);
        o["satir"] = s.salon().satir;
        o["sutun"] = s.salon().sutun;
        o["plan_cakisma"] = s.planCakismasi();
    }
    return jsonYanit(d);
}

static ApiYanit olaylar(Cihaz& c, long sonra) {
    JsonDocument d;
    JsonArray a = d.to<JsonArray>();
    int n = 0;
    for (auto& o : c.olaylar()) {
        if (o.no <= sonra) continue;
        if (++n > 100) break;
        JsonObject x = a.add<JsonObject>();
        x["no"] = o.no;
        x["zaman"] = tarihSaatMetni(o.zaman);
        x["tur"] = o.tur;
        x["ders"] = o.ders;
        x["numara"] = o.numara;
        x["ad_soyad"] = o.ad_soyad;
        x["durum"] = o.durum;
        x["koltuk"] = o.koltuk;
        x["ayrinti"] = o.ayrinti;
    }
    return jsonYanit(d);
}

static ApiYanit dersler(Cihaz& c) {
    JsonDocument d;
    JsonArray a = d.to<JsonArray>();
    for (auto& ders : c.veri().dersler()) {
        auto ogr = c.veri().ogrenciler(ders.kod);
        auto genel = c.veri().sablonlar();
        int kayitli = 0;
        for (auto& o : ogr) {
            bool var = o.sablon_id > 0;
            for (auto& g : genel) var |= g.numara == o.numara;   // başka dersteki kaydıyla da tanınır
            kayitli += var;
        }
        JsonObject x = a.add<JsonObject>();
        x["kod"] = ders.kod;
        x["ad"] = ders.ad;
        x["ogrenci"] = (int)ogr.size();
        x["kayitli"] = kayitli;
    }
    return jsonYanit(d);
}

static ApiYanit ogrenciler(Cihaz& c, const std::string& ders) {
    Ders dd;
    if (!c.veri().dersBul(ders, dd)) return hata(404, "Ders yok: " + ders);
    JsonDocument d;
    JsonArray a = d.to<JsonArray>();
    auto genel = c.veri().sablonlar();
    for (auto& o : c.veri().ogrenciler(ders)) {
        JsonObject x = a.add<JsonObject>();
        x["numara"] = o.numara; x["ad"] = o.ad; x["soyad"] = o.soyad; x["sablon_id"] = o.sablon_id;
        int g = 0;
        for (auto& s : genel) if (s.numara == o.numara) g = s.sablon_id;
        x["kayitli"] = g > 0;                     // parmağı sensörde var (bu ya da başka ders)
        x["ortak"] = g > 0 && o.sablon_id == 0;   // başka dersteki kaydıyla tanınıyor
        x["sablon_genel"] = g;
    }
    return jsonYanit(d);
}

static ApiYanit tablo(Cihaz& c) {
    JsonDocument d;
    const std::string& tur = c.sonOturum();
    d["tur"] = tur;
    d["acik"] = c.mod() == Mod::DERS || c.mod() == Mod::SINAV;
    JsonArray a = d["satirlar"].to<JsonArray>();
    if (tur == "DERS") {
        DersYoklama& y = c.yoklama();
        d["ders"] = y.ders();
        d["baslangic"] = tarihSaatMetni(y.baslangic());
        d["bitis"] = tarihSaatMetni(y.bitis());
        d["dosya"] = y.dosya();
        for (auto& s : y.tablo()) {
            JsonObject x = a.add<JsonObject>();
            x["numara"] = s.ogrenci.numara; x["ad"] = s.ogrenci.ad; x["soyad"] = s.ogrenci.soyad;
            x["durum"] = yoklamaDurumKodu(s.durum);
            x["saat"] = s.zaman ? tarihSaatMetni(s.zaman).substr(11) : "";
            x["cikis_saati"] = s.cikis ? tarihSaatMetni(s.cikis).substr(11) : "";
            if (y.devamsizlikBelli(s)) x["devamsizlik"] = devamsizlikDegeri(s.durum, s.cikis != 0);
        }
    } else if (tur == "SINAV") {
        SinavModu& sv = c.sinav();
        d["ders"] = sv.ders();
        d["baslangic"] = tarihSaatMetni(sv.baslangic());
        d["dosya"] = sv.dosya();
        d["satir"] = sv.salon().satir;
        d["sutun"] = sv.salon().sutun;
        for (auto& s : sv.tablo()) {
            JsonObject x = a.add<JsonObject>();
            x["numara"] = s.ogrenci.numara; x["ad"] = s.ogrenci.ad; x["soyad"] = s.ogrenci.soyad;
            x["durum"] = sinavDurumKodu(s.durum);
            x["koltuk"] = s.durum == SinavDurumu::GIRDI ? koltukAdi(s.koltuk, sv.salon()) : "";
            x["saat"] = s.zaman ? tarihSaatMetni(s.zaman).substr(11) : "";
        }
    }
    return jsonYanit(d);
}

static ApiYanit dosyalar(Cihaz& c, IDepo& depo, const std::string& ders) {
    JsonDocument d;
    JsonArray a = d.to<JsonArray>();
    for (auto& ad : depo.listele("/" + ders)) a.add(ad);
    (void)c;
    return jsonYanit(d);
}

static ApiYanit dosya(IDepo& depo, const std::string& yol) {
    if (yol.empty() || yol[0] != '/' || yol.find("..") != std::string::npos) return hata(400, "Geçersiz yol");
    ApiYanit y;
    if (!depo.oku(yol, y.govde)) return hata(404, "Dosya yok: " + yol);
    y.tur = "text/csv; charset=utf-8";
    return y;
}

ApiYanit apiIsle(Cihaz& c, const std::string& yontem, const std::string& yol,
                 const std::map<std::string, std::string>& sorgu, const std::string& govde, uint32_t ms, int64_t simdi) {
    if (yontem == "GET") {
        if (yol == "/api/durum") return durum(c, ms, simdi);
        if (yol == "/api/olaylar") return olaylar(c, std::atol(sorguDegeri(sorgu, "sonra").c_str()));
        if (yol == "/api/dersler") return dersler(c);
        if (yol == "/api/ogrenciler") return ogrenciler(c, sorguDegeri(sorgu, "ders"));
        if (yol == "/api/tablo") return tablo(c);
        if (yol == "/api/dosyalar") return dosyalar(c, c.depo(), sorguDegeri(sorgu, "ders"));
        if (yol == "/api/dosya") return dosya(c.depo(), sorguDegeri(sorgu, "yol"));
    }
    if (yontem == "POST" && yol == "/api/komut") {
        ApiYanit y;
        y.govde = c.komut(govde, ms, simdi);
        y.kod = y.govde.find("\"ok\":true") != std::string::npos ? 200 : 400;
        return y;
    }
    return hata(404, "Bilinmeyen uç: " + yontem + " " + yol);
}

}  // namespace cekirdek
