"""test_excel.py — öğrenci listesini Excel'den içe aktarma (V4).
Örnek dosyalar: WindowsKurulum/ornek_excel/ (5 kişilik liste, 10 kişilik listenin alt kümesi)."""
import io
import time
from pathlib import Path

import gorunum as g
import pytest
from openpyxl import Workbook

ORNEK = Path(__file__).resolve().parents[2] / "WindowsKurulum" / "ornek_excel"


def liste(ad):
    ogr, atlanan = g.ogrenci_dosyasi_coz(ad, (ORNEK / ad).read_bytes())
    assert atlanan == 0
    return ogr


def excel(satirlar):
    wb, b = Workbook(), io.BytesIO()
    for s in satirlar:
        wb.active.append(s)
    wb.save(b)
    return b.getvalue()


def kaydet_hepsi(c, ders):
    """Kayıt Modu'nu sonuna kadar yürütür (her öğrenci iki okutma). Döner: okutma sayısı"""
    assert c.kayit_baslat(ders)["ok"]
    n = 0
    while (k := c.durum()["kayit"])["adim"] != "BITTI":
        assert n < 60, "kayıt ilerlemiyor"
        c.sahte_okut(k["numara"])
        n += 1
        time.sleep(0.3)      # hız 10: 3 sn sanal (okut + kaldır)
    c.komut("kayit_bitir")
    return n


def test_ornek_dosyalar():
    on, bes = liste("ogrenci_listesi_10.xlsx"), liste("ogrenci_listesi_5.xlsx")
    assert len(on) == 10 and len(bes) == 5
    assert all(o in on for o in bes)                          # numara, ad ve soyad aynı
    assert len({o["numara"] for o in on}) == 10
    assert on[2] == {"numara": "99020003", "ad": "Çağrı", "soyad": "Öztürk"}


def test_once_10_kaydedilir_sonra_5_yuklenir(sanal_cihaz):
    c = sanal_cihaz
    c.komut("hiz", deger=10)
    once = c.durum()["sablon"]
    assert c.ders_ekle("DERS10", "On Kişilik", liste("ogrenci_listesi_10.xlsx"))["mesaj"] == "DERS10: 10 öğrenci"
    assert kaydet_hepsi(c, "DERS10") == 20
    r = c.ders_ekle("DERS5", "Beş Kişilik", liste("ogrenci_listesi_5.xlsx"))
    assert r["mesaj"] == "DERS5: 5 öğrenci" and r["uyarilar"] == []
    assert kaydet_hepsi(c, "DERS5") == 0                      # hiç okutma gerekmez
    assert c.durum()["sablon"] == once + 10                   # yeni parmak izi oluşmadı
    on = {o["numara"]: o["sablon_id"] for o in c.ogrenciler("DERS10")}
    bes = {o["numara"]: o["sablon_id"] for o in c.ogrenciler("DERS5")}
    assert len(bes) == 5 and all(on[n] == s > 0 for n, s in bes.items())


def test_iki_liste_once_yuklenir_sonra_kaydedilir(sanal_cihaz):
    c = sanal_cihaz
    c.komut("hiz", deger=10)
    c.ders_ekle("DERS10", "On", liste("ogrenci_listesi_10.xlsx"))
    c.ders_ekle("DERS5", "Beş", liste("ogrenci_listesi_5.xlsx"))
    assert kaydet_hepsi(c, "DERS5") == 10
    assert sum(o["ortak"] for o in c.ogrenciler("DERS10")) == 5
    assert kaydet_hepsi(c, "DERS10") == 10                    # yalnız kalan 5 öğrenci
    assert all(o["kayitli"] for o in c.ogrenciler("DERS10"))
    # aynı Excel ikinci kez yüklenirse kimse çoğalmaz, parmaklar korunur
    assert c.ders_ekle("DERS10", "On", liste("ogrenci_listesi_10.xlsx"))["mesaj"] == "DERS10: 10 öğrenci"
    assert all(o["kayitli"] for o in c.ogrenciler("DERS10"))


def test_5_kisilik_derste_yoklama(sanal_cihaz):
    """DERS5 yoklamasında listedeki tanınır; yalnız 10'luk listede olan öğrenci reddedilir."""
    c = sanal_cihaz
    c.komut("hiz", deger=10)
    c.ders_ekle("DERS10", "On", liste("ogrenci_listesi_10.xlsx"))
    kaydet_hepsi(c, "DERS10")
    c.ders_ekle("DERS5", "Beş", liste("ogrenci_listesi_5.xlsx"))
    c.komut("hiz", deger=1)
    simdi = c.durum()["saat"][:16]
    assert c.yoklama_baslat("DERS5", simdi)["ok"]
    for numara, beklenen in [("99020008", "GELDI"), ("99020001", "DERSTE_YOK")]:
        son = c.durum()["son_olay"]
        c.sahte_okut(numara)
        time.sleep(2)
        assert [o["durum"] for o in c.olaylar(son) if o["numara"] == numara] == [beklenen]


@pytest.mark.parametrize("satirlar, beklenen, atlanan", [
    ([["Soyad", "Öğrenci No", "Ad"], ["Koç", 123, "Ali"]], [("123", "Ali", "Koç")], 0),             # sütun sırası farklı
    ([["SINIF LİSTESİ"], [], ["NUMARA", "ADI", "SOYADI"], ["0045", "İnci", "Ak"]], [("0045", "İnci", "Ak")], 0),
    ([[123.0, "Ali", "Koç"], [124, "Ece", "Su"]], [("123", "Ali", "Koç"), ("124", "Ece", "Su")], 0),  # başlıksız
    ([["Numara", "Ad", "Soyad"], [1, "Ali", None], [None, None, None], ["x1", "A", "B"], [2, "Ece", "Su"]],
     [("2", "Ece", "Su")], 2),                                                                     # eksik/hatalı satır
])
def test_excel_bicimleri(satirlar, beklenen, atlanan):
    ogr, a = g.ogrenci_excel_coz(excel(satirlar))
    assert [(o["numara"], o["ad"], o["soyad"]) for o in ogr] == beklenen and a == atlanan


def test_bozuk_dosya_ve_windows_csv():
    with pytest.raises(ValueError):
        g.ogrenci_dosyasi_coz("liste.xlsx", b"bu bir excel degil")
    metin = "numara;ad;soyad\r\n99020004;İrem;Güneş\r\n"
    for kodlama in ("utf-8-sig", "utf-8", "cp1254"):          # Türkçe Windows Excel'i CSV'yi cp1254 kaydeder
        ogr, _ = g.ogrenci_dosyasi_coz("liste.csv", metin.encode(kodlama))
        assert ogr == [{"numara": "99020004", "ad": "İrem", "soyad": "Güneş"}]
