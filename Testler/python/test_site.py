"""test_site.py — Adım 8: Streamlit sitesi (AppTest) + sanal cihaz.
Her sayfa çalıştırılır; formlar doldurulup gönderilir; sonuç cihazdan (API) doğrulanır."""
import datetime as dt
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


def saat(metin):
    return dt.time.fromisoformat(metin)


def yoklama_baslat_tikla(at):
    at.run()                                 # saat/tarih seçimi işlenir (form yok), sonra düğmeye basılır
    assert not at.button(key="yok_baslat").disabled
    at.button(key="yok_baslat").click().run()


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
    assert "BLM2001" in list(at.dataframe[0].value["Kod"])   # yeni ders üstteki tabloda hemen görünür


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
    yoklama_baslat_tikla(at)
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
    at.number_input(key="sin_satir").set_value(4)
    at.number_input(key="sin_sutun").set_value(9).run()
    assert not at.warning                                  # 30 öğrenci, 36 koltuk
    at.button(key="sin_baslat").click().run()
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


def test_sinav_koltuk_yetersiz_uyarisi(sanal_cihaz):
    at = site(sanal_cihaz.adres, "Sınav")
    at.number_input(key="sin_satir").set_value(4)
    at.number_input(key="sin_sutun").set_value(5).run()       # 20 koltuk < 30 öğrenci
    hatasiz(at)
    assert any("Koltuk yetersiz" in w.value for w in at.warning)
    assert at.button(key="sin_baslat").disabled                # yetersizken başlatılamaz


def test_saat_gecersiz_uyarisi(saati_bozuk_cihaz):
    at = site(saati_bozuk_cihaz.adres, "Genel bakış")
    hatasiz(at)
    assert any("saati geçersiz" in w.value for w in at.sidebar.warning)


def test_ders_ekle_isim_uyarisi_ve_silme(sanal_cihaz):
    at = site(sanal_cihaz.adres, "Dersler")
    girdi = {t.label: t for t in at.text_input}
    girdi["Ders kodu"].set_value("YENI")
    girdi["Ders adı"].set_value("Yeni")
    at.text_area[0].set_value("99011001;Ahmet;Yilmaz\n99019999;Yeni;Kişi\n")
    at.button(key="FormSubmitter:ders_ekle-Dersi kaydet").click().run()
    hatasiz(at)
    assert any("Ahmet Yılmaz" in w.value for w in at.warning)
    # dersi seç ve sil
    secim = at.selectbox(key="ders_liste")
    secim.set_value(next(o for o in secim.options if o.startswith("YENI"))).run()
    at.checkbox(key="sil_ders_onay").check().run()
    at.button(key="sil_ders_btn").click().run()
    hatasiz(at)
    assert "YENI" not in [d["kod"] for d in sanal_cihaz.dersler()]


def test_sensor_temizle_onayli(sanal_cihaz):
    at = site(sanal_cihaz.adres, "Dersler")
    assert at.button(key="temizle_btn").disabled
    at.text_input(key="temizle_onay").set_value("EVET").run()
    at.button(key="temizle_btn").click().run()
    hatasiz(at)
    assert sanal_cihaz.durum()["sablon"] == 0


def test_koyu_temada_tablo_yazisi_koyu():
    """Renkli satırlarda yazı rengi açıkça koyu verilir (koyu temada beyaz yazı açık zeminde okunmaz)."""
    import gorunum
    st = gorunum.durum_tablosu([{"numara": "1", "durum": "GELDI", "devamsizlik": 0.5}], ["numara", "durum", "devamsizlik"])
    html = st.to_html()
    assert "color: #111111" in html.replace(":#", ": #") or "color:#111111" in html
    assert "0,5" in html


def test_yoklama_ret_mesaji_gorunur(sanal_cihaz):
    """Reddedilen başlatmanın mesajı sayfa yenilendikten sonra da görünür (eski tablo yanıltmasın)."""
    sanal_cihaz.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    sanal_cihaz.oturum_bitir()
    at = site(sanal_cihaz.adres, "Ders Yoklama")
    at.time_input(key="yok_s").set_value(__import__("datetime").time(13, 0))
    at.date_input(key="yok_t").set_value(__import__("datetime").date(2026, 12, 4))
    yoklama_baslat_tikla(at)
    hatasiz(at)
    assert any("zaten alınmış" in e.value for e in at.error)
    assert any("Son yoklama" in h.value for h in at.subheader)
    # ertesi gün → reddedilir, mesaj görünür
    at.date_input(key="yok_t").set_value(__import__("datetime").date(2026, 12, 5))
    yoklama_baslat_tikla(at)
    assert any("en fazla 30 dk" in e.value for e in at.error)


def test_yoklama_acilis_geri_sayimi(sanal_cihaz):
    sanal_cihaz.yoklama_baslat("BLM4021", "2026-12-04 13:15")   # saat 12:50 → açılış 13:00
    at = site(sanal_cihaz.adres, "Ders Yoklama")
    hatasiz(at)
    assert any("sonra açılacak" in i.value and "13:00" in i.value for i in at.info)


def test_cikis_geri_sayimi_ve_erken_bitirme(sanal_cihaz):
    c = sanal_cihaz
    c.yoklama_baslat("BLM4021", "2026-12-04 13:00", 120)
    c.zaman_ilerlet(39 * 60)                                  # 13:29: giriş hâlâ açık
    at = site(c.adres, "Ders Yoklama")
    hatasiz(at)
    assert at.button(key="erken_bitir").disabled and at.checkbox(key="erken_onay").disabled
    assert any("sonra bitirilebilir" in i.value for i in at.info)
    c.zaman_ilerlet(2 * 60)                                   # 13:31: giriş kapandı, ders sürüyor
    at.run()
    hatasiz(at)
    assert any("Çıkış okutması" in i.value and "15:00" in i.value for i in at.info)
    assert any(m.label == "Gelmedi" and m.value == "30" for m in at.metric)   # giriş kapandı: artık "Bekleniyor" değil
    assert at.button(key="erken_bitir").disabled              # onay kutusu işaretli değil
    at.checkbox(key="erken_onay").check().run()
    at.button(key="erken_bitir").click().run()
    hatasiz(at)
    o = c.durum()["oturum"]
    assert o["cikis_acik"] and o["bitis"].startswith("2026-12-04 13:31")
    assert o["kapanis_sn"] - o["bitis_sn"] == 900             # 15 dk
    c.sahte_okut("99011009")                                  # girişi yok → yalnız çıkış
    time.sleep(1.5)
    at.run()
    assert any(m.label == "Yalnız çıkış" and m.value == "1" for m in at.metric)
    assert "◐ Yalnız çıkış" in set(at.dataframe[0].value["durum"])


def test_cikis_saati_cihaza_gider(sanal_cihaz):
    """Süre değil çıkış saati girilir; aradaki süre (110 dk) cihaza gönderilir."""
    at = site(sanal_cihaz.adres, "Ders Yoklama")
    assert not [n for n in at.number_input if "süre" in n.label.lower()]
    at.date_input(key="yok_t").set_value(dt.date(2026, 12, 4))
    at.time_input(key="yok_s").set_value(saat("13:00"))
    at.time_input(key="yok_c").set_value(saat("14:50"))
    yoklama_baslat_tikla(at)
    hatasiz(at)
    o = sanal_cihaz.durum()["oturum"]
    assert o["sure_dk"] == 110 and o["bitis"].startswith("2026-12-04 14:50")


@pytest.mark.parametrize("bas, cikis, uygun, metin", [
    ("13:00", "13:45", False, "45 dk"), ("13:00", "13:49", False, "49 dk"), ("13:00", "13:50", True, "50 dk"),
    ("13:00", "18:00", True, "300 dk"), ("13:00", "18:01", False, "önce ya da"),
    ("13:00", "12:30", False, "önce ya da"), ("13:00", "13:00", False, "önce ya da"),
    ("23:30", "00:30", True, "60 dk")])
def test_cikis_saati_kontrolu(sanal_cihaz, bas, cikis, uygun, metin):
    at = site(sanal_cihaz.adres, "Ders Yoklama")
    at.time_input(key="yok_s").set_value(saat(bas)).run()      # tarayıcıdaki gibi sırayla
    at.time_input(key="yok_c").set_value(saat(cikis)).run()
    hatasiz(at)
    assert at.button(key="yok_baslat").disabled is not uygun
    kutular = at.success if uygun else at.error
    assert any(metin in k.value for k in kutular)


def test_cikis_saati_onerisi(sanal_cihaz):
    """Öneri başlangıç + 50 dk'dır ve başlangıcı izler; elle girilen çıkış saati ise değişmez."""
    at = site(sanal_cihaz.adres, "Ders Yoklama")
    assert at.time_input(key="yok_c").value == saat("13:45")      # cihaz saati 12:50 → başlangıç 12:55
    at.time_input(key="yok_s").set_value(saat("13:10")).run()
    assert at.time_input(key="yok_c").value == saat("14:00")
    at.time_input(key="yok_c").set_value(saat("15:00")).run()
    at.time_input(key="yok_s").set_value(saat("13:20")).run()
    assert at.time_input(key="yok_c").value == saat("15:00")
    at.sidebar.radio[0].set_value("Dersler").run()                # sayfadan çıkıp dönünce öneri yenilenir
    at.sidebar.radio[0].set_value("Ders Yoklama").run()
    hatasiz(at)
    assert at.time_input(key="yok_c").value == saat("13:45")


def test_oturumu_bitir_derste_onay_ister(sanal_cihaz):
    sanal_cihaz.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    at = site(sanal_cihaz.adres, "Ders Yoklama")
    bitir = lambda: next(b for b in at.sidebar.button if b.label == "Oturumu bitir")  # noqa: E731
    bitir().click().run()
    assert sanal_cihaz.durum()["mod"] == "DERS"               # onaysız kapanmaz
    assert any("devamsızlık yazar" in w.value for w in at.sidebar.warning)
    at.sidebar.checkbox(key="hemen_kapat").check().run()
    bitir().click().run()
    hatasiz(at)
    assert sanal_cihaz.durum()["mod"] == "BEKLEME"
