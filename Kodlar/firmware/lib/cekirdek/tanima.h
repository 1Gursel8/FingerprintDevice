// tanima.h — hafızadaki parmak izleriyle karşılaştırma (Adım 3).
// 1) AS608 tampon 1'deki parmağı kendi belleğindeki TÜM şablonlarla karşılaştırır (Search) → şablon no + skor
// 2) Şablon no, /sablonlar.csv tablosundan öğrenciye çevrilir.
#pragma once
#include <string>
#include "arayuzler.h"
#include "veri.h"

namespace cekirdek {

enum class TanimaKod {
    TANINDI,          // eşleşme bulundu, öğrenci belli
    TANINMADI,        // sensörde eşleşen şablon yok
    SAHIPSIZ_SABLON,  // sensörde eşleşme var ama tabloda sahibi yok (dosya/sensör uyuşmazlığı)
    SENSOR_HATASI
};
const char* tanimaKodAdi(TanimaKod k);

struct TanimaSonucu {
    TanimaKod kod = TanimaKod::TANINMADI;
    Ogrenci ogrenci;
    int sablon_id = -1;
    int skor = 0;
};

// ParmakOkuyucu HAZIR olayından (özellik tampon 1'de) sonra çağrılır
TanimaSonucu tani(ISensor& sensor, Veri& veri);

// Öğrenci bu dersin listesinde mi?
bool derseKayitli(Veri& veri, const std::string& ders, const std::string& numara);

// Bekleme modundaki tanıma için ekran mesajı (KARARLAR R3):
//   eşleşme → öğrenci bilgileri + yeşil LED;  eşleşme yok → hata mesajı + kırmızı LED yanıp söner + buzzer
Mesaj tanimaMesaji(const TanimaSonucu& s, const std::string& saat);

}  // namespace cekirdek
