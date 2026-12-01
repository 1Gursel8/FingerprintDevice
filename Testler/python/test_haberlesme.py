"""test_haberlesme.py — Adım 7: Mac ↔ cihaz haberleşmesi (sanal cihaz, gerçek HTTP).
Çalıştırma: .venv/bin/python -m pytest Testler/python -v"""
import time

import pytest
from cihaz_istemci import BaglantiHatasi, CihazIstemci


def okut_ve_bekle(c, numara, son):
    """Okutur, olay görünene kadar (en çok 3 sn) çeker. Döner: yeni olaylar"""
    c.sahte_okut(numara=numara)
    for _ in range(60):
        yeni = [o for o in c.olaylar(son) if o["numara"] == numara]
        if yeni:
            return yeni
        time.sleep(0.05)
    return []


def test_baglanti_ve_durum(sanal_cihaz):
    d = sanal_cihaz.durum()
    assert d["mod"] == "BEKLEME" and d["sensor"] is True and d["sablon"] == 40
    assert d["saat"].startswith("2026-12-04 12:50")
    assert sanal_cihaz.sanal_mi()


def test_dersler_ve_ogrenciler(sanal_cihaz):
    dersler = {d["kod"]: d for d in sanal_cihaz.dersler()}
    assert dersler["BLM4021"]["ogrenci"] == 30 and dersler["BLM4021"]["kayitli"] == 30
    assert dersler["BLM3011"]["ad"] == "Mikroişlemciler"
    ogr = sanal_cihaz.ogrenciler("BLM4021")
    assert ogr[3]["soyad"] == "Şahin"   # Türkçe harfler bozulmadan
    assert sanal_cihaz.ogrenciler("YOK") == []


def test_yoklama_canli_akis(sanal_cihaz):
    c = sanal_cihaz
    assert c.yoklama_baslat("BLM4021", "2026-12-04 13:00")["ok"]
    son = c.durum()["son_olay"]
    o = okut_ve_bekle(c, "99011001", son)
    assert o and o[0]["durum"] == "GELDI" and o[0]["ad_soyad"] == "Ahmet Yılmaz"
    son = o[-1]["no"]
    c.zaman_ilerlet(30 * 60)   # 12:50 + 30 dk = 13:20 → geç aralığı (13:15–13:30)
    o = okut_ve_bekle(c, "99011002", son)
    assert o[0]["durum"] == "GEC_GELDI"
    t = c.tablo()
    durum = {s["numara"]: s for s in t["satirlar"]}
    assert durum["99011001"]["durum"] == "GELDI" and durum["99011002"]["durum"] == "GEC_GELDI"
    assert "devamsizlik" not in durum["99011002"]      # çıkışa kadar kesinleşmez
    # dosya cihazdan indirilebilir ve tabloyla aynı
    csv = c.dosya(t["dosya"])
    assert "99011002;Ayşe;Demir;GEC_GELDI" in csv


def test_otomatik_kapanis_ve_devamsizlik(sanal_cihaz):
    c = sanal_cihaz
    c.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    c.zaman_ilerlet(45 * 60)   # 13:35 → yalnız giriş kapanmış olmalı, oturum açık
    time.sleep(0.3)
    assert c.durum()["mod"] == "DERS"
    assert {s["durum"] for s in c.tablo()["satirlar"]} == {"GELMEDI"}
    c.zaman_ilerlet(26 * 60)   # 14:01 → bitiş (13:50) + 10 dk geçti
    for _ in range(40):
        if c.durum()["mod"] == "BEKLEME":
            break
        time.sleep(0.05)
    assert c.durum()["mod"] == "BEKLEME"
    assert "devamsizlik.csv" in c.dosyalar("BLM4021")
    dv = c.dosya("/BLM4021/devamsizlik.csv")
    assert dv.count(";1;1;0;0;1;0;0") == 30   # toplam 1, 1 oturum, 0 geldi, 0 geç, 1 gelmedi, 0 çıkışsız, 0 yalnız çıkış


def test_sinav_koltuk(sanal_cihaz):
    c = sanal_cihaz
    assert c.sinav_baslat("BLM4021", "2026-12-04 13:00", 5, 7)["ok"]
    d = c.durum()
    assert d["mod"] == "SINAV" and d["oturum"]["satir"] == 5 and d["oturum"]["plan_cakisma"] == 0
    son = d["son_olay"]
    o = okut_ve_bekle(c, "99011010", son)
    assert o[0]["durum"] == "GIRDI" and len(o[0]["koltuk"]) >= 2
    assert c.durum()["ekran"]["buyuk"] == o[0]["koltuk"]   # OLED'de büyük punto koltuk
    t = c.tablo()
    assert t["tur"] == "SINAV" and t["sutun"] == 7


def test_komut_hatalari(sanal_cihaz):
    c = sanal_cihaz
    assert c.yoklama_baslat("YOK", "2026-12-04 13:00")["ok"] is False
    assert c.sinav_baslat("BLM4021", "2026-12-04 13:00", 0, 7)["ok"] is False
    assert c.komut("bilinmeyen")["ok"] is False
    assert c.oturum_bitir()["ok"] is False


def test_olay_sayfalama(sanal_cihaz):
    c = sanal_cihaz
    c.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    son = c.durum()["son_olay"]
    for n in ["99011003", "99011004", "99011005"]:
        okut_ve_bekle(c, n, son)
    hepsi = c.olaylar(son)
    assert [o["numara"] for o in hepsi] == ["99011003", "99011004", "99011005"]
    assert c.olaylar(hepsi[-1]["no"]) == []
    assert [o["no"] for o in hepsi] == sorted(o["no"] for o in hepsi)


def test_cihaz_yokken_hata_firlatir():
    c = CihazIstemci("http://127.0.0.1:9", zaman_asimi=0.3)
    assert c.bagli_mi() is False
    with pytest.raises(BaglantiHatasi):
        c.durum()


def test_yeni_olaylar_ve_acilis(sanal_cihaz):
    c = sanal_cihaz
    d = c.durum()
    assert isinstance(d["acilis"], int) and d["saat_gecerli"] is True
    ilk = c.yeni_olaylar(d)
    assert ilk and ilk[0]["no"] == 1
    assert c.yeni_olaylar(c.durum()) == []
    c.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    yeni = c.yeni_olaylar(c.durum())
    assert [o["durum"] for o in yeni] == ["YOKLAMA_BASLADI"]
    # cihaz "yeniden başladı" (acilis değişti) → baştan alınır
    assert c.yeni_olaylar({"acilis": -1})[0]["no"] == 1


def test_saat_gecersiz(saati_bozuk_cihaz):
    c = saati_bozuk_cihaz
    d = c.durum()
    assert d["saat_gecerli"] is False and d["ekran"]["satirlar"][3] == "SAATİ EŞİTLEYİN"
    r = c.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    assert r["ok"] is False and "saati eşitleyin" in r["mesaj"]
    assert c.saat_ayarla("2026-12-04 12:50")["ok"]
    assert c.durum()["saat_gecerli"] is True
    assert c.yoklama_baslat("BLM4021", "2026-12-04 13:00")["ok"]


def test_ortak_ve_silme(sanal_cihaz):
    c = sanal_cihaz
    r = c.ders_ekle("YENI", "Yeni", [{"numara": "99011001", "ad": "Ahmet", "soyad": "Yilmaz"},
                                    {"numara": "99019999", "ad": "Yeni", "soyad": "Kişi"}])
    assert any("Ahmet Yılmaz" in u for u in r["uyarilar"])
    o = {x["numara"]: x for x in c.ogrenciler("YENI")}
    assert o["99011001"]["kayitli"] and not o["99019999"]["kayitli"]
    sablon_once = c.durum()["sablon"]
    assert c.ogrenci_sil("YENI", "99011001")["ok"]          # başka derslerde var → parmak korunur
    assert c.durum()["sablon"] == sablon_once
    assert c.ders_sil("BLM3011")["ok"]                       # 31–40 yalnız bu dersteydi → 10 parmak silinir
    assert c.durum()["sablon"] == sablon_once - 10
    assert c.sensor_temizle()["ok"] and c.durum()["sablon"] == 0


def test_erken_okutma_ve_tekrar_yoklama(sanal_cihaz):
    c = sanal_cihaz
    assert c.yoklama_baslat("BLM4021", "2026-12-04 13:15")["ok"]   # saat 12:50 → 25 dk önce (≤ 30 dk)
    son = c.durum()["son_olay"]
    o = okut_ve_bekle(c, "99011001", son)
    assert o[0]["durum"] == "HENUZ_ACILMADI"
    c.oturum_bitir()
    r = c.yoklama_baslat("BLM4021", "2026-12-04 13:15")
    assert r["ok"] is False and "zaten" in r["mesaj"]


def test_baslatma_sinirlari(sanal_cihaz):
    c = sanal_cihaz   # saat 12:50
    r = c.yoklama_baslat("BLM4021", "2026-12-05 13:00")
    assert r["ok"] is False and "en fazla 30 dk" in r["mesaj"]
    r = c.sinav_baslat("BLM4021", "2026-12-05 13:00", 6, 8)
    assert r["ok"] is False and "en fazla 30 dk" in r["mesaj"]
    r = c.sinav_baslat("BLM4021", "2026-12-04 13:00", 4, 5)        # 30 öğrenci, 20 koltuk
    assert r["ok"] is False and "Koltuk yetersiz" in r["mesaj"]
    assert c.durum()["mod"] == "BEKLEME"


def test_cikis_akisi_ve_devamsizlik(sanal_cihaz):
    """Geldi/geç × çıkış var/yok + yalnız çıkış + gelmedi: altı durum gerçek HTTP akışıyla."""
    c = sanal_cihaz   # saat 12:50
    r = c.yoklama_baslat("BLM4021", "2026-12-04 13:00", 90)
    assert r["ok"] and "14:15–14:40" in r["mesaj"]
    def okut(numara):
        o = okut_ve_bekle(c, numara, c.durum()["son_olay"])
        return o[0]["durum"]
    assert okut("99011001") == "GELDI" and okut("99011002") == "GELDI"
    c.zaman_ilerlet(30 * 60)                     # 13:20
    assert okut("99011003") == "GEC_GELDI" and okut("99011004") == "GEC_GELDI"
    c.zaman_ilerlet(30 * 60)                     # 13:50
    assert okut("99011001") == "ZATEN_VAR"       # çıkış henüz açılmadı
    assert okut("99011005") == "KAPALI"          # girişi yok, çıkış da açılmadı
    c.zaman_ilerlet(30 * 60)                     # 14:20
    time.sleep(0.3)
    assert c.durum()["oturum"]["cikis_acik"] is True
    assert okut("99011001") == "CIKIS_ALINDI" and okut("99011003") == "CIKIS_ALINDI"
    assert okut("99011001") == "ZATEN_CIKTI" and okut("99011005") == "YALNIZ_CIKIS"
    o = c.durum()["oturum"]
    assert o["cikan"] == 3 and o["yalniz_cikis"] == 1
    c.zaman_ilerlet(21 * 60)                     # 14:41 → kapanır
    time.sleep(0.5)
    assert c.durum()["mod"] == "BEKLEME"
    dev = {s["numara"]: s["devamsizlik"] for s in c.tablo()["satirlar"]}
    assert [dev[f"9901100{i}"] for i in range(1, 7)] == [0, 0.5, 0.5, 1, 0.5, 1]
    assert "99011005;" in c.dosya(c.tablo()["dosya"]) and ";YALNIZ_CIKIS;;0.5;14:2" in c.dosya(c.tablo()["dosya"])


def test_erken_bitirme_ve_sure_siniri(sanal_cihaz):
    c = sanal_cihaz
    assert "50–300" in c.yoklama_baslat("BLM4021", "2026-12-04 13:00", 40)["mesaj"]
    assert c.ders_erken_bitir()["ok"] is False
    assert c.yoklama_baslat("BLM4021", "2026-12-04 13:00", 120)["ok"]
    c.zaman_ilerlet(39 * 60)                     # 13:29
    assert "en erken 13:30" in c.ders_erken_bitir()["mesaj"]
    c.zaman_ilerlet(2 * 60)                      # 13:31
    r = c.ders_erken_bitir()
    assert r["ok"] and "15 dk" in r["mesaj"]
    o = c.durum()["oturum"]
    assert o["cikis_acik"] is True and o["bitis"].startswith("2026-12-04 13:31")
    assert o["kapanis_sn"] - o["bitis_sn"] == 15 * 60
    c.zaman_ilerlet(14 * 60)                     # bitiş + 14 dk: hâlâ açık
    time.sleep(0.5)
    assert c.durum()["mod"] == "DERS" and c.durum()["oturum"]["cikis_acik"]
    c.zaman_ilerlet(60)                          # bitiş + 15 dk
    time.sleep(0.5)
    assert c.durum()["mod"] == "BEKLEME"
