"""test_site.py — Adım 8: Streamlit sitesi (AppTest) + sanal cihaz.
Her sayfa çalıştırılır; formlar doldurulup gönderilir; sonuç cihazdan (API) doğrulanır."""
import os
import time
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[2] / "Kodlar" / "site" / "app.py")


def site(adres, sayfa=None):
    os.environ["CIHAZ_ADRES"] = adres
    at = AppTest.from_file(APP, default_timeout=20).run()
    if sayfa:
        at.sidebar.radio[0].set_value(sayfa).run()
    return at


def hatasiz(at):
    assert not at.exception, [e.message for e in at.exception]


@pytest.mark.parametrize("sayfa", ["Genel bakış", "Dersler", "Kayıt Modu", "Ders Yoklama", "Sınav",
                                   "Dosyalar ve raporlar"])
def test_her_sayfa_acilir(sanal_cihaz, sayfa):
    at = site(sanal_cihaz.adres, sayfa)
    hatasiz(at)
    assert at.header[0].value == sayfa


def test_cihaz_yokken_cokmez():
    at = site("http://127.0.0.1:9", "Ders Yoklama")
    hatasiz(at)
    assert any("bağlı değil" in e.value for e in at.sidebar.error)


def test_ders_ekle_formu(sanal_cihaz):
    at = site(sanal_cihaz.adres, "Dersler")
    form_girdileri = [t for t in at.text_input if t.label in ("Ders kodu", "Ders adı")]
    form_girdileri[0].set_value("BLM2001")
    form_girdileri[1].set_value("Veri Yapıları")
    at.text_area[0].set_value("numara;ad;soyad\n99012001;Deniz;Kaya\n99012002;Ece;Ak\n")
    at.button(key="FormSubmitter:ders_ekle-Dersi kaydet").click().run()   # form değerleri gönderimle birlikte işlenir
    hatasiz(at)
    kodlar = {d["kod"]: d for d in sanal_cihaz.dersler()}
    assert kodlar["BLM2001"]["ogrenci"] == 2 and kodlar["BLM2001"]["ad"] == "Veri Yapıları"


def test_kayit_modu_baslat(sanal_cihaz):
    sanal_cihaz.ders_ekle("YENI", "Yeni Ders", [{"numara": "99013001", "ad": "Can", "soyad": "Su"}])
    at = site(sanal_cihaz.adres, "Kayıt Modu")
    at.selectbox(key="kayit_ders").set_value(next(o for o in at.selectbox(key="kayit_ders").options if "YENI" in o)).run()
    next(b for b in at.button if b.label == "Kayıt modunu başlat").click().run()
    hatasiz(at)
    d = sanal_cihaz.durum()
    assert d["mod"] == "KAYIT" and d["kayit"]["numara"] == "99013001"


def test_yoklama_baslat_ve_canli_tablo(sanal_cihaz):
    at = site(sanal_cihaz.adres, "Ders Yoklama")
    at.time_input(key="yok_s").set_value(__import__("datetime").time(13, 0))
    at.date_input(key="yok_t").set_value(__import__("datetime").date(2026, 12, 4))
    at.button(key="FormSubmitter:yoklama-Yoklamayı başlat").click().run()
    hatasiz(at)
    assert sanal_cihaz.durum()["mod"] == "DERS"
    sanal_cihaz.sahte_okut("99011001")
    time.sleep(1.5)
    at.run()
    hatasiz(at)
    assert any(m.label == "Geldi" and m.value == "1" for m in at.metric)
    df = at.dataframe[0].value
    assert "✓ Geldi" in set(df["durum"])


def test_sinav_baslat_ve_salon(sanal_cihaz):
    at = site(sanal_cihaz.adres, "Sınav")
    at.time_input(key="sin_s").set_value(__import__("datetime").time(13, 0))
    at.date_input(key="sin_t").set_value(__import__("datetime").date(2026, 12, 4))
    at.number_input[0].set_value(4)
    at.number_input[1].set_value(9)
    at.button(key="FormSubmitter:sinav-Sınavı başlat").click().run()
    hatasiz(at)
    d = sanal_cihaz.durum()
    assert d["mod"] == "SINAV" and d["oturum"]["sutun"] == 9
    sanal_cihaz.sahte_okut("99011007")
    time.sleep(1.5)
    at.run()
    hatasiz(at)
    salon = [m.value for m in at.markdown if 'class="salon"' in m.value]
    assert salon and "007" in salon[0]


def test_dosyalar_indirme(sanal_cihaz):
    sanal_cihaz.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    sanal_cihaz.oturum_bitir()
    at = site(sanal_cihaz.adres, "Dosyalar ve raporlar")
    hatasiz(at)
    secenekler = at.selectbox[1].options
    assert "devamsizlik.csv" in secenekler and any(s.startswith("yoklama_") for s in secenekler)
    at.selectbox[1].set_value("devamsizlik.csv").run()
    hatasiz(at)
    assert len(at.get("download_button")) == 2
