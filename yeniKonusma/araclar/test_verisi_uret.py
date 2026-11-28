"""Sentetik test verisi üretici (TESTLER.md §3).

Gerçek öğrenci verisi kullanılmaz: isimler uydurmadır, numaralar gerçek bir öğrenciyle
çakışmasın diye 99011xxx aralığındadır, Wi-Fi şifresi sahtedir. Çıktı her çalıştırmada aynıdır.

Kullanım (proje kökünde):
    python araclar/test_verisi_uret.py --cikti test_verileri/bugun
    python araclar/test_verisi_uret.py --cikti test_verileri/bugun --ogrencisiz

Üretilen dosyalar (UTF-8, ';' ayırıcı, satır sonu \\n):
    ogrenciler.csv, dersler.csv, yanyana.csv, ayarlar.json, OKU_BENI.txt
Bu dosyalar firmware/data/ klasörüne kopyalanıp uploadfs ile cihaza yüklenir.
"""
import argparse
import json
import os

AD = ["Ahmet", "Ayşe", "Mehmet", "Zeynep", "Mustafa", "Elif", "Emre", "Büşra", "Can", "Gülşah",
      "Oğuz", "İpek", "Şule", "Çağrı", "Ümit", "Özge", "Barış", "Derya", "Kerem", "Selin",
      "Tuğba", "Yiğit", "Irmak", "Hakan", "Nur"]
SOYAD = ["Yılmaz", "Demir", "Kaya", "Şahin", "Çelik", "Yıldız", "Öztürk", "Aydın", "Arslan", "Doğan",
         "Kılıç", "Aslan", "Çetin", "Kara", "Koç", "Kurt", "Özdemir", "Şimşek", "Polat", "Güneş",
         "Erdoğan", "Akın", "Ünal", "Işık", "Bulut"]

# Proje grupları (sıra numarası 1..25 → 99011001..99011025)
GRUPLAR = {"P1": [1, 5, 9], "P2": [12, 16, 20], "P3": [3, 14, 22]}
# Önceki sınavlarda aynı masada oturmuş çiftler
ESKI_ESLER = [(2, 7), (4, 11), (6, 13), (8, 15), (10, 19)]
DERSLER = [("TEST101", "Test Dersi", 100), ("DEMO", "Kısa Demo Dersi", 20), ("BASKA101", "Başka Ders", 100)]


def numara(i):
    """Sıra numarasını (1..25) test öğrenci numarasına çevirir."""
    return f"990110{i:02d}"


def yaz(yol, metin):
    """Dosyayı UTF-8 (BOM'suz) ve \\n satır sonuyla yazar."""
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        f.write(metin)


def ogrenciler(bos):
    """ogrenciler.csv içeriği: 1–23 TEST101|DEMO, 24–25 yalnız BASKA101."""
    satirlar = ["sablon_id;numara;ad;soyad;grup;dersler"]
    if bos:
        return "\n".join(satirlar) + "\n"
    grup_of = {i: g for g, uyeler in GRUPLAR.items() for i in uyeler}
    for i in range(1, 26):
        dersler = "TEST101|DEMO" if i <= 23 else "BASKA101"
        satirlar.append(f"{i};{numara(i)};{AD[i - 1]};{SOYAD[i - 1]};{grup_of.get(i, '')};{dersler}")
    return "\n".join(satirlar) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Sentetik test verisi üretir.")
    ap.add_argument("--cikti", required=True, help="çıktı klasörü")
    ap.add_argument("--ogrencisiz", action="store_true",
                    help="ogrenciler.csv yalnız başlıkla yazılır (gerçek parmakla yapılan testler için)")
    a = ap.parse_args()
    os.makedirs(a.cikti, exist_ok=True)

    yaz(os.path.join(a.cikti, "ogrenciler.csv"), ogrenciler(a.ogrencisiz))
    yaz(os.path.join(a.cikti, "dersler.csv"),
        "kod;ad;sure_dk\n" + "".join(f"{k};{ad};{s}\n" for k, ad, s in DERSLER))
    yaz(os.path.join(a.cikti, "yanyana.csv"),
        "numara1;numara2\n" + "".join(f"{numara(x)};{numara(y)}\n" for x, y in ESKI_ESLER))
    yaz(os.path.join(a.cikti, "ayarlar.json"),
        json.dumps({"cihaz_id": "D1", "wifi_sifre": "yoklama123"}, ensure_ascii=False) + "\n")

    gruplar = ", ".join(f"{g}={{{', '.join(numara(i)[-2:] for i in u)}}}" for g, u in GRUPLAR.items())
    esler = ", ".join(f"{{{numara(x)[-2:]}, {numara(y)[-2:]}}}" for x, y in ESKI_ESLER)
    ogr = "boş (öğrenciler panelden kaydedilir)" if a.ogrencisiz else \
        "25 öğrenci, 99011001–99011025; 1–23 TEST101 ve DEMO'ya, 24–25 yalnız BASKA101'e kayıtlı"
    yaz(os.path.join(a.cikti, "OKU_BENI.txt"), f"""SENTETİK TEST VERİSİ (gerçek kişi değildir)

ogrenciler.csv : {ogr}
                 sablon_id 1–25 sensörde gerçek parmağa karşılık gelmez; yalnız sensörsüz testler
                 (seri port 'okut <id>') içindir.
gruplar        : {gruplar}
yanyana.csv    : önceki sınav eşleri {esler}
dersler.csv    : TEST101 (100 dk), DEMO (20 dk), BASKA101 (100 dk)
ayarlar.json   : cihaz D1, Wi-Fi ağı Yoklama-D1, şifre yoklama123 (sahte)

Yükleme: dosyaları firmware/data/ klasörüne kopyala, sonra 'pio run -t uploadfs'.
UYARI: uploadfs cihazdaki tüm dosyaları (öğrenciler, kayıtlar, eski eşler) siler.
""")
    print(f"Yazıldı: {a.cikti}")


if __name__ == "__main__":
    main()
