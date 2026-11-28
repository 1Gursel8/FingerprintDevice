// arayuzler.h — çekirdeğin donanıma bağlandığı soyut arayüzler.
// Çekirdek (lib/cekirdek) Arduino.h içermez; ESP32'de gerçek sınıflar (src/donanim),
// Mac'te sahte sınıflar (SahteSensor, BellekDepo, DiskDepo) bu arayüzleri uygular.
#pragma once
#include <cstdint>
#include <functional>
#include <string>
#include <vector>

namespace cekirdek {

// ---------------- Parmak izi sensörü (AS608) ----------------
// AS608 şablonları KENDİ flash belleğinde saklar ve aramayı kendisi yapar.
// Komutlar: GenImg (goruntuAl), Img2Tz (ozellikCikar), Search (ara),
//           RegModel (modelOlustur), Store (modelKaydet), DeletChar (sablonSil).
enum class SensorKod {
    TAMAM,           // işlem başarılı
    PARMAK_YOK,      // sensörde parmak yok
    GORUNTU_KOTU,    // görüntü/özellik çıkarılamadı (kuru, kısmi, kirli parmak)
    BULUNAMADI,      // aramada eşleşen şablon yok
    UYUSMADI,        // iki okutma aynı parmağa ait değil (kayıt)
    DOLU,            // şablon belleği dolu
    ILETISIM_HATASI  // UART cevap vermedi
};

struct AramaSonucu {
    SensorKod kod = SensorKod::BULUNAMADI;
    int sablon_id = -1;   // bulunduysa şablon numarası (1..kapasite)
    int skor = 0;         // eşleşme güveni (AS608: 0..~300)
};

class ISensor {
public:
    virtual ~ISensor() = default;
    virtual bool baslat() = 0;                    // bağlantı + şifre doğrulama
    virtual int kapasite() = 0;                   // en fazla şablon sayısı
    virtual int sablonSayisi() = 0;               // kayıtlı şablon sayısı
    virtual bool parmakVar() = 0;                 // TOUCH pini (ya da görüntü denemesi)
    virtual SensorKod goruntuAl() = 0;            // GenImg
    virtual SensorKod ozellikCikar(int tampon) = 0;  // Img2Tz → tampon 1 veya 2
    virtual AramaSonucu ara() = 0;                // Search (tampon 1)
    virtual SensorKod modelOlustur() = 0;         // RegModel (tampon 1 + 2)
    virtual SensorKod modelKaydet(int id) = 0;    // Store
    virtual SensorKod sablonSil(int id) = 0;      // DeletChar
    virtual SensorKod tumunuSil() = 0;            // Empty: sensördeki TÜM şablonları siler
};

// ---------------- Geri bildirim (OLED + RGB LED + buzzer) ----------------
enum class Renk { KAPALI, YESIL, KIRMIZI, MAVI, SARI, SONUK_MAVI };
enum class LedDesen { KAPALI, SABIT, YANIP_SONME };
enum class BipDesen { SESSIZ, KISA, IKI_KISA, ALARM };

// Ekranda gösterilecek bir mesaj. 4 satır metin, isteğe bağlı büyük punto satır.
struct Mesaj {
    std::string satir[4];
    std::string buyuk;            // boş değilse büyük puntoyla (ör. koltuk "C4")
    Renk renk = Renk::SONUK_MAVI;
    LedDesen led = LedDesen::SABIT;
    BipDesen bip = BipDesen::SESSIZ;
    uint32_t sure_ms = 0;         // 0 = süresiz (bekleme ekranı)
};

// Kısa yoldan mesaj kurar
inline Mesaj mesajYap(Renk renk, LedDesen led, BipDesen bip, uint32_t sure_ms, const std::string& s1,
                      const std::string& s2 = "", const std::string& s3 = "", const std::string& s4 = "") {
    Mesaj m;
    m.satir[0] = s1; m.satir[1] = s2; m.satir[2] = s3; m.satir[3] = s4;
    m.renk = renk; m.led = led; m.bip = bip; m.sure_ms = sure_ms;
    return m;
}

class IGeriBildirim {
public:
    virtual ~IGeriBildirim() = default;
    virtual void goster(const Mesaj& m, uint32_t simdi_ms) = 0;  // ekranı çiz, desenleri başlat
    virtual void guncelle(uint32_t simdi_ms) = 0;                // LED/buzzer desenlerini ilerlet
};

// ---------------- Dosya deposu (LittleFS / disk / RAM) ----------------
// Yollar "/" ile başlar: "/dersler.csv", "/BLM4021/ogrenciler.csv".
class IDepo {
public:
    virtual ~IDepo() = default;
    virtual bool var(const std::string& yol) = 0;
    virtual bool oku(const std::string& yol, std::string& icerik) = 0;
    virtual bool yaz(const std::string& yol, const std::string& icerik) = 0;   // üzerine yazar
    virtual bool ekle(const std::string& yol, const std::string& satir) = 0;   // sona ekler
    virtual bool sil(const std::string& yol) = 0;
    virtual std::vector<std::string> listele(const std::string& klasor) = 0;   // dosya adları
    // Dosyayı satır satır okur (büyük dosyayı belleğe tek seferde almamak için; LittleFS akışla uygular)
    virtual bool satirlariOku(const std::string& yol, const std::function<void(const std::string&)>& f) {
        std::string icerik;
        if (!oku(yol, icerik)) return false;
        size_t bas = 0;
        while (bas < icerik.size()) {
            size_t son = icerik.find('\n', bas);
            if (son == std::string::npos) son = icerik.size();
            std::string satir = icerik.substr(bas, son - bas);
            if (!satir.empty() && satir.back() == '\r') satir.pop_back();
            if (!satir.empty()) f(satir);
            bas = son + 1;
        }
        return true;
    }
};

}  // namespace cekirdek
