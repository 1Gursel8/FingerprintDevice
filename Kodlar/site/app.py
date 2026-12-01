"""app.py — Parmak İzi Yoklama Sistemi: hocanın bilgisayarda açtığı Streamlit sitesi (Adım 8).

Çalıştırma (proje kökünde):
    macOS:   .venv/bin/streamlit run Kodlar/site/app.py
    Windows: .venv\\Scripts\\streamlit run Kodlar\\site\\app.py
Cihaz adresi (yan panel): gerçek cihaz http://192.168.4.1 (bilgisayar "Yoklama-D1" ağına bağlı) · sanal cihaz http://127.0.0.1:8080

Sayfalar: Genel bakış (canlı ekran + olay akışı) · Dersler · Kayıt Modu · Ders Yoklama · Sınav · Dosyalar ve raporlar.
Canlı bölümler st.fragment(run_every=1) ile her saniye yalnız kendini yeniler.
"""
import datetime as dt
import os
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))
import gorunum as g  # noqa: E402
from cihaz_istemci import BaglantiHatasi, CihazIstemci  # noqa: E402

st.set_page_config(page_title="Parmak İzi Yoklama", page_icon="🖐️", layout="wide")
st.markdown(g.CSS, unsafe_allow_html=True)

SAYFALAR = ["Genel bakış", "Dersler", "Kayıt Modu", "Ders Yoklama", "Sınav", "Dosyalar ve raporlar"]
MIN_DERS_DK, MAX_DERS_DK = 50, 300   # ders_yoklama.h ile aynı (cihaz da ayrıca kontrol eder)
VARSAYILAN_ADRES = os.environ.get("CIHAZ_ADRES", "http://127.0.0.1:8080")


def istemci():
    return CihazIstemci(st.session_state.get("adres", VARSAYILAN_ADRES), zaman_asimi=2.0)


def guvenli(f, *a, **k):
    """Cihaz isteği; bağlantı yoksa None döner (sayfa çökmez)."""
    try:
        return f(*a, **k)
    except BaglantiHatasi:
        return None


def komut_sonucu(sonuc):
    if sonuc is None:
        st.error("Cihaza ulaşılamadı.")
    elif sonuc.get("ok"):
        mesaj = sonuc.get("mesaj", "Tamam")
        (st.warning if "UYARI" in mesaj else st.success)(mesaj)
        for u in sonuc.get("uyarilar", []):
            st.warning(u)
    else:
        st.error(sonuc.get("mesaj", "Hata"))


def komut_ve_yenile(sonuc):
    """Komut sonucunu saklayıp sayfayı yeniler; mesaj yenilemeden sonra gösterilir (kaybolmasın)."""
    st.session_state["bildirim"] = sonuc
    st.rerun()


def sayi(x):
    """0.5 → '0,5' (Türkçe ondalık)"""
    return f"{x:g}".replace(".", ",")


def cihaz_saati(durum):
    try:
        return dt.datetime.strptime(durum["saat"], "%Y-%m-%d %H:%M:%S")
    except (TypeError, KeyError, ValueError):
        return dt.datetime.now()


def ders_secimi(anahtar):
    dersler = guvenli(istemci().dersler) or []
    if not dersler:
        st.info("Cihazda ders yok. Önce **Dersler** sayfasından ders ve öğrenci listesi ekleyin.")
        return None
    secenek = {f"{d['kod']} — {d['ad']} ({d['ogrenci']} öğrenci)": d["kod"] for d in dersler}
    return secenek[st.selectbox("Ders", list(secenek), key=anahtar)]


def baslangic_secimi(anahtar, durum, kolonlar=None):
    """Başlangıç tarih + saati (varsayılan: cihaz saatinin bir sonraki 5 dakikası). Döner: datetime"""
    s = cihaz_saati(durum)
    s = (s + dt.timedelta(minutes=5 - s.minute % 5)).replace(second=0)
    a, b = kolonlar or st.columns(2)
    tarih = a.date_input("Tarih", s.date(), key=anahtar + "_t")
    saat = b.time_input("Başlangıç saati", s.time(), step=300, key=anahtar + "_s")
    return dt.datetime.combine(tarih, saat)


def cikis_saati_secimi(anahtar, kolon, bas):
    """Dersin çıkış saati. Elle değiştirilmediği sürece başlangıç + 50 dk'yı izler. Döner: ders süresi (dk)"""
    ss, elle = st.session_state, anahtar + "_elle"
    if anahtar not in ss:
        ss[elle] = False
    if not ss[elle]:
        ss[anahtar] = (bas + dt.timedelta(minutes=MIN_DERS_DK)).time()
    cikis = kolon.time_input("Çıkış saati (ders bitişi)", step=300, key=anahtar,
                             on_change=lambda: ss.update({elle: True}))
    if cikis is None:
        return None
    bitis = dt.datetime.combine(bas.date(), cikis)
    if bitis <= bas:   # gece yarısını aşan ders (ör. 23:30–00:30); yanlış girişte süre 300 dk'yı aşar ve reddedilir
        bitis += dt.timedelta(days=1)
    return int((bitis - bas).total_seconds() // 60)


def sure_kontrolu(bas, sure):
    """Başlangıç–çıkış arasını gösterir; ders başlatılabiliyorsa True."""
    if sure is None:
        st.error("Çıkış saatini girin.")
        return False
    bitis = bas + dt.timedelta(minutes=sure)
    if sure < MIN_DERS_DK:
        st.error(f"Ders en az **{MIN_DERS_DK} dk** olmalı: {bas:%H:%M}–{bitis:%H:%M} arası **{sure} dk**. "
                 f"Çıkış saati en erken **{bas + dt.timedelta(minutes=MIN_DERS_DK):%H:%M}** olabilir.")
        return False
    if sure > MAX_DERS_DK:
        st.error(f"Çıkış saati ({bitis:%H:%M}) başlangıçtan ({bas:%H:%M}) önce ya da ders {MAX_DERS_DK // 60} saatten "
                 "uzun. Çıkış saatini düzeltin.")
        return False
    st.success(f"Ders **{bas:%H:%M}–{bitis:%H:%M}**, **{sure} dk** · çıkış okutması "
               f"{bitis - dt.timedelta(minutes=15):%H:%M}–{bitis + dt.timedelta(minutes=10):%H:%M}")
    return True


# ------------------------------------------------------------------ yan panel
with st.sidebar:
    st.title("🖐️ Parmak İzi Yoklama")
    st.text_input("Cihaz adresi", value=VARSAYILAN_ADRES, key="adres",
                  help="Gerçek cihaz: http://192.168.4.1 · Sanal cihaz: http://127.0.0.1:8080")

    @st.fragment(run_every=1.0)
    def kenar_durum():
        d = guvenli(istemci().durum)
        if d is None:
            st.error("● Cihaza bağlı değil")
            return
        st.success(f"● Bağlı — {d['saat'][11:16]}")
        if not d.get("saat_gecerli", True):
            st.warning("⚠ Cihaz saati geçersiz (RTC/pil). **Saati eşitle** düğmesine basın; eşitlenmeden yoklama ve "
                       "sınav başlatılamaz.")
        st.caption(f"Mod: **{d['mod']}** · sensör: {'tamam' if d['sensor'] else 'YOK'} · şablon: {d['sablon']}")

    kenar_durum()
    # adres çubuğundan sayfa seçilebilir: ?sayfa=Sınav (yer imi için)
    ilk = st.query_params.get("sayfa", SAYFALAR[0])
    sayfa = st.radio("Sayfa", SAYFALAR, index=SAYFALAR.index(ilk) if ilk in SAYFALAR else 0, key="sayfa")
    c1, c2 = st.columns(2)
    if c1.button("Saati eşitle", help="Cihaz saatini bu bilgisayarın saatine ayarlar"):
        komut_sonucu(guvenli(istemci().saat_ayarla, dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    bitir = c2.button("Oturumu bitir", help="Açık yoklamayı / sınavı HEMEN kapatır. Dersi erken bitirmek için bunu değil, "
                                            "Ders Yoklama sayfasındaki 'Dersi erken bitir'i kullanın.")
    if (guvenli(istemci().durum) or {}).get("mod") == "DERS":
        onay = st.checkbox("Çıkış okutmalarını beklemeden kapat", key="hemen_kapat",
                           help="Çıkış okutmamış öğrencilere devamsızlık yazılır.")
        if bitir and not onay:
            st.warning("Ders açık: hemen kapatmak çıkış okutmamış herkese devamsızlık yazar. Yine de kapatmak için "
                       "kutuyu işaretleyip tekrar basın.")
            bitir = False
    if bitir:
        komut_sonucu(guvenli(istemci().oturum_bitir))

    if guvenli(istemci().sanal_mi):
        with st.expander("🧪 Sanal cihaz (test)", expanded=True):
            ogr = {}
            for d in guvenli(istemci().dersler) or []:
                for o in guvenli(istemci().ogrenciler, d["kod"]) or []:
                    ogr[f"{o['numara']} {o['ad']} {o['soyad']}"] = o["numara"]
            secim = st.selectbox("Parmak", ["Kayıtsız parmak"] + sorted(ogr), key="sahte_ogr")
            if st.button("Parmağı okut", key="sahte_okut", type="primary"):
                c = istemci()
                guvenli(c.sahte_okut, parmak=99999) if secim == "Kayıtsız parmak" else guvenli(c.sahte_okut, ogr[secim])
            z1, z2, z3 = st.columns(3)
            for kol, dk in [(z1, 1), (z2, 5), (z3, 15)]:
                if kol.button(f"+{dk} dk", key=f"ileri{dk}"):
                    guvenli(istemci().zaman_ilerlet, dk * 60)


# ------------------------------------------------------------------ sayfalar
def sayfa_genel():
    st.header("Genel bakış")

    @st.fragment(run_every=1.0)
    def canli():
        c = istemci()
        d = guvenli(c.durum)
        if d is None:
            st.warning("Cihaza bağlı değil. Adresi kontrol edin (gerçek cihazda bilgisayar 'Yoklama-D1' ağına bağlı olmalı).")
            return
        sol, sag = st.columns([1, 1])
        with sol:
            st.subheader("Cihaz ekranı (canlı)")
            st.markdown(g.oled_html(d["ekran"]), unsafe_allow_html=True)
            m1, m2, m3 = st.columns(3)
            m1.metric("Mod", d["mod"])
            m2.metric("Kayıtlı parmak", d["sablon"])
            m3.metric("Saat", d["saat"][11:19])
            if d.get("oturum"):
                o = d["oturum"]
                st.info(f"Açık oturum: **{o['tur']} {o['ders']}** · başlangıç {o['baslangic'][11:16]}")
        with sag:
            st.subheader("Canlı olay akışı")
            olay = guvenli(c.olaylar, max(0, d["son_olay"] - 25)) or []
            if olay:
                df = pd.DataFrame(olay)[::-1]
                df["durum"] = df["durum"].map(lambda x: g.OLAY_ETIKET.get(x, x))
                df["saat"] = df["zaman"].str[11:19]
                st.dataframe(df[["saat", "durum", "ad_soyad", "numara", "koltuk", "tur"]],
                             hide_index=True, width="stretch", height=420)

    canli()


def sayfa_dersler():
    st.header("Dersler")
    c = istemci()
    ders_tablosu = st.container()   # form işlendikten sonra doldurulur: yeni ders hemen görünsün
    st.subheader("Ders ekle / öğrenci listesi yükle")
    st.caption("Ders kodu dosya adlarında kullanılır (ör. BLM4021 → /BLM4021/yoklama_….csv). Liste: Excel (.xlsx; "
               "sütunlar Numara, Ad, Soyad) ya da CSV (her satırda `numara;ad;soyad`). Var olan derse yüklenirse yeni öğrenciler eklenir, kayıtlı parmaklar korunur.")
    with st.form("ders_ekle"):
        a, b = st.columns([1, 2])
        kod = a.text_input("Ders kodu", placeholder="BLM4021")
        ad = b.text_input("Ders adı", placeholder="Gömülü Sistemler")
        dosya = st.file_uploader("Öğrenci listesi (Excel ya da CSV)", type=["xlsx", "csv", "txt"])
        metin = st.text_area("…ya da buraya yapıştırın", placeholder="99011001;Ahmet;Yılmaz\n99011002;Ayşe;Demir")
        if st.form_submit_button("Dersi kaydet", type="primary"):
            hata, atlanan = None, 0
            try:
                ogr, atlanan = (g.ogrenci_dosyasi_coz(dosya.name, dosya.getvalue()) if dosya
                                else (g.ogrenci_listesi_coz(metin), 0))
                if dosya and not ogr:
                    hata = "Dosyada öğrenci bulunamadı. Sütunlar Numara, Ad, Soyad olmalı."
            except ValueError as e:
                hata = str(e)
            if not (kod or ad):
                st.error("Ders kodu ya da adı gerekli.")
            elif hata:
                st.error(hata)
            else:
                if dosya:
                    st.info(f"{dosya.name}: {len(ogr)} öğrenci okundu."
                            + (f" {atlanan} satır eksik/hatalı olduğu için atlandı." if atlanan else ""))
                komut_sonucu(guvenli(c.ders_ekle, kod, ad, ogr))
    dersler = guvenli(c.dersler) or []
    if dersler:
        ders_tablosu.dataframe(pd.DataFrame(dersler).rename(columns={
            "kod": "Kod", "ad": "Ders", "ogrenci": "Öğrenci", "kayitli": "Parmağı kayıtlı"}), hide_index=True)
        st.subheader("Öğrenciler")
        kod = ders_secimi("ders_liste")
        ogr = guvenli(c.ogrenciler, kod) or []
        if ogr:
            df = pd.DataFrame(ogr)
            df["parmak"] = [("✓ kayıtlı (ortak, şablon %d)" % o.get("sablon_genel", 0)) if o.get("ortak")
                            else ("✓ kayıtlı (şablon %d)" % o["sablon_id"]) if o.get("kayitli", o["sablon_id"])
                            else "✗ kayıtsız" for o in ogr]
            st.dataframe(df[["numara", "ad", "soyad", "parmak"]], hide_index=True, width="stretch")
            st.caption("\"ortak\": parmağı başka bir derste kaydedilmiş, bu derste de tanınır.")
        with st.expander("Silme"):
            st.caption("Öğrenci başka bir derste yoksa parmak izi sensörden de silinir. Ders silinince yoklama / "
                       "sınav dosyaları cihazda kalır.")
            if ogr:
                secim = st.selectbox("Öğrenci", [f"{o['numara']} {o['ad']} {o['soyad']}" for o in ogr], key="sil_ogr")
                if st.button("Öğrenciyi bu dersten sil", key="sil_ogr_btn"):
                    komut_sonucu(guvenli(c.ogrenci_sil, kod, secim.split()[0]))
            onay = st.checkbox(f"{kod} dersini silmek istediğimi onaylıyorum", key="sil_ders_onay")
            if st.button("Dersi sil", disabled=not onay, key="sil_ders_btn"):
                komut_ve_yenile(guvenli(c.ders_sil, kod))
    with st.expander("⚠ Sensörü temizle (tüm parmak izleri)"):
        st.caption("Sensördeki TÜM parmak izlerini ve şablon tablosunu siler; dersler ve öğrenci listeleri kalır, "
                   "herkesin yeniden kaydı gerekir. Geri alınamaz.")
        onay2 = st.text_input("Onay için EVET yazın", key="temizle_onay")
        if st.button("Sensörü temizle", disabled=onay2 != "EVET", key="temizle_btn"):
            komut_sonucu(guvenli(c.sensor_temizle))


def sayfa_kayit():
    st.header("Kayıt Modu")
    st.caption("Seçilen dersin listesi sırayla dolaşılır: cihaz ekranında sıradaki öğrenci görünür, öğrenci aynı parmağı "
               "iki kez okutur. Başka derste parmağı kayıtlı öğrenci okutma yapmadan eşlenir.")
    c = istemci()
    d = guvenli(c.durum) or {}
    if d.get("mod") != "KAYIT":
        kod = ders_secimi("kayit_ders")
        if kod:
            ogr = guvenli(c.ogrenciler, kod) or []
            kayitsiz = sum(1 for o in ogr if not o.get("kayitli", o["sablon_id"]))
            if kayitsiz:
                st.caption(f"Bu derste parmağı henüz kayıtlı olmayan **{kayitsiz}** öğrenci var "
                           f"(toplam {len(ogr)}).")
            else:
                st.info("Bu dersin tüm öğrencilerinin parmağı zaten kayıtlı; kayıt modu başlatılırsa hemen "
                        "tamamlanır. Yeni öğrenci eklemek için **Dersler** sayfasını kullanın.")
        if kod and st.button("Kayıt modunu başlat", type="primary"):
            komut_ve_yenile(guvenli(c.kayit_baslat, kod))
        return
    a, b, _ = st.columns([1, 1, 3])
    if a.button("Sıradakini atla"):
        komut_sonucu(guvenli(c.komut, "kayit_atla"))
    if b.button("Kaydı bitir"):
        komut_ve_yenile(guvenli(c.komut, "kayit_bitir"))

    @st.fragment(run_every=1.0)
    def canli():
        d = guvenli(istemci().durum) or {}
        k = d.get("kayit")
        if not k:
            st.info("Kayıt modu kapalı.")
            return
        st.markdown(g.oled_html(d["ekran"]), unsafe_allow_html=True)
        tamam = k["adim"] == "BITTI"
        st.progress(min(1.0, (k["sira"] - (0 if tamam else 1)) / max(1, k["toplam"])),
                    text=f"{k['ders']}: {min(k['sira'], k['toplam'])}/{k['toplam']}")
        m = st.columns(4)
        m[0].metric("Sıradaki", "—" if tamam else k["ad_soyad"])
        m[1].metric("Yeni kayıt", k["kaydedilen"])
        m[2].metric("Ortak (okutmasız)", k["ortak"])
        m[3].metric("Atlanan", k["atlanan"])
        adim = {"OKUT1": "1. okutma bekleniyor", "KALDIR": "parmağı kaldırın", "OKUT2": "2. okutma bekleniyor",
                "BITTI": "✓ liste tamamlandı"}
        st.caption(f"Adım: **{adim.get(k['adim'], k['adim'])}**")
        if tamam and k["kaydedilen"] == 0 and k["atlanan"] == 0:
            st.info(f"Kaydedilecek öğrenci yoktu: hepsinin parmağı zaten kayıtlıydı "
                    f"({k['ortak']} öğrenci başka dersteki kaydıyla eşlendi). \"Kaydı bitir\" ile çıkabilirsiniz.")

    canli()


def sayfa_yoklama():
    st.header("Ders Yoklama")
    st.caption("Yoklama başlangıçtan **15 dk önce** açılır · ilk 15 dk **Geldi** (0 devamsızlık) · 15–30 dk "
               "**Geç geldi** (0,5) · 30. dakikada giriş kapanır, okutmayanlar **Gelmedi** (1).  \n"
               "**Çıkış okutması zorunlu:** ders bitiminden **15 dk önce** açılır, **10 dk sonra** kapanır. Çıkış "
               "okutmayan: Geldi → **0,5**, Geç geldi → **1** devamsızlık. Girişi olmayıp **yalnız çıkış** okutan: **0,5**. "
               "Oturum bitişten 10 dk sonra kendiliğinden kapanır.  \n"
               "**Erken bitirme:** 30. dakikadan itibaren yapılabilir; çıkış okutması hemen açılır ve **15 dk** açık kalır.")
    c = istemci()
    d = guvenli(c.durum) or {}
    if d.get("mod") not in ("DERS", "SINAV", "KAYIT"):
        # Form değil: çıkış saati değişince ders süresi hemen kontrol edilir
        with st.container(border=True):
            kod = ders_secimi("yok_ders")
            k1, k2, k3 = st.columns(3)
            bas = baslangic_secimi("yok", d, (k1, k2))
            sure = cikis_saati_secimi("yok_c", k3, bas)
            uygun = sure_kontrolu(bas, sure)
            st.caption("Başlangıç en fazla **30 dk sonrası** olabilir; aynı ders için aynı başlangıç saati ikinci kez "
                       "kullanılamaz.")
            if st.button("Yoklamayı başlat", type="primary", key="yok_baslat", disabled=not (kod and uygun)):
                komut_ve_yenile(guvenli(c.yoklama_baslat, kod, f"{bas:%Y-%m-%d %H:%M}", sure))
    elif d.get("mod") != "DERS":
        st.warning(f"Cihaz şu an {d.get('mod')} modunda.")

    @st.fragment(run_every=1.0)
    def canli():
        c = istemci()
        d = guvenli(c.durum) or {}
        t = guvenli(c.tablo) or {}
        if t.get("tur") != "DERS":
            return
        o = d.get("oturum") if d.get("mod") == "DERS" else None
        satir = t["satirlar"]
        say = pd.Series([s["durum"] for s in satir]).value_counts()
        if o and "erken_bitir_sn" not in o:
            st.error("Karttaki yazılım eski (yeni erken bitirme ve yalnız çıkış kuralları yok). Karta bu sürümün yazılımını yükleyin: "
                     "`pio run -e esp32dev -t upload`")
            return
        if o:
            st.subheader(f"{t['ders']} — {t['baslangic'][:16]} (açık)")
            gecen = o["gecen_sn"]
            acilis = (dt.datetime.strptime(t["baslangic"], "%Y-%m-%d %H:%M:%S") - dt.timedelta(minutes=15))
            if gecen < -900:
                kalan = -900 - gecen
                st.info(f"⏳ Yoklama **{kalan // 60} dk {kalan % 60} sn** sonra açılacak ({acilis:%H:%M}). "
                        f"Ders başlangıcı {t['baslangic'][11:16]}; okutmalar açılıştan itibaren alınır.")
            elif gecen < 0:
                st.progress((gecen + 900) / 2700, text=f"Yoklama açık — derse {(-gecen) // 60} dk {(-gecen) % 60} sn "
                                                       f"var (bu sürede okutanlar Geldi sayılır)")
            elif gecen < o["giris_kapanis_sn"]:
                asama = "Geldi süresi" if gecen < 900 else "Geç geldi süresi"
                kalan = (900 - gecen) if gecen < 900 else (o["giris_kapanis_sn"] - gecen)
                st.progress(min(1.0, (gecen + 900) / 2700),
                            text=f"{asama}: {kalan // 60} dk {kalan % 60} sn kaldı (giriş 30. dk'da kapanır)")
            elif not o["cikis_acik"]:
                kalan = max(0, o["cikis_acilis_sn"] - gecen)
                st.info(f"📘 Giriş kapandı, ders sürüyor. Çıkış okutması **{kalan // 60} dk {kalan % 60} sn** sonra "
                        f"açılacak (ders bitişi {o['bitis'][11:16]}).")
            else:
                kalan = max(0, o["kapanis_sn"] - gecen)
                toplam = o["kapanis_sn"] - o["cikis_acilis_sn"]
                st.progress(min(1.0, max(0.0, 1 - kalan / toplam)),
                            text=f"🚪 ÇIKIŞ OKUTMASI AÇIK — {kalan // 60} dk {kalan % 60} sn kaldı "
                                 f"(ders bitişi {o['bitis'][11:16]}, sonra oturum kapanır)")
            st.caption(f"Ders {o['baslangic'][11:16]}–{o['bitis'][11:16]} ({o['sure_dk']} dk)")
            if gecen < o["bitis_sn"]:
                with st.expander("Dersi erken bitir"):
                    st.caption("Ders bitişi **şimdi** olur: çıkış okutması hemen açılır ve **15 dk** açık kalır, sonra "
                               "oturum kapanır. Geldi / geç geldi ile karışmaması için en erken **30. dakikada** "
                               "(giriş kapanınca) bitirilebilir.")
                    erken = gecen >= o["erken_bitir_sn"]
                    if not erken:
                        kalan = o["erken_bitir_sn"] - gecen
                        st.info(f"En erken {kalan // 60} dk {kalan % 60} sn sonra bitirilebilir.")
                    onay = st.checkbox("Dersi şimdi bitirmek istiyorum", key="erken_onay", disabled=not erken)
                    if st.button("Dersi erken bitir", key="erken_bitir", type="primary", disabled=not (erken and onay)):
                        komut_ve_yenile(guvenli(c.ders_erken_bitir))
        else:
            st.subheader(f"Son yoklama: {t['ders']} — {t['baslangic'][:16]} (kapandı)")
            st.caption("Bu, kapanmış son yoklamadır. Yeni yoklama için yukarıdaki formu kullanın.")
        m = st.columns(6)
        m[0].metric("Geldi", int(say.get("GELDI", 0)))
        m[1].metric("Geç geldi", int(say.get("GEC_GELDI", 0)))
        m[2].metric("Bekleniyor" if o and o["gecen_sn"] < o["giris_kapanis_sn"] else "Gelmedi", int(say.get("BEKLENIYOR", 0) + say.get("GELMEDI", 0)))
        m[3].metric("Yalnız çıkış", int(say.get("YALNIZ_CIKIS", 0)))
        m[4].metric("Çıkış okutan", sum(1 for s in satir if s.get("cikis_saati")))
        m[5].metric("Toplam devamsızlık", sayi(sum(s.get('devamsizlik', 0) for s in satir)))
        st.dataframe(g.durum_tablosu(satir, ["numara", "ad", "soyad", "durum", "saat", "cikis_saati",
                                             "devamsizlik"]),
                     hide_index=True, width="stretch", height=min(38 * len(satir) + 40, 640))

    canli()


def sayfa_sinav():
    st.header("Sınav")
    st.caption("Giriş penceresi: başlangıçtan **15 dk önce → 5 dk sonra**. Okutma hem yoklama alır hem koltuk verir; "
               "koltuklar, öğrencilerin o dersin önceki sınavlarındaki sağ/sol/ön/arka komşularıyla yine komşu "
               "olmayacağı şekilde sınav başında planlanır.")
    c = istemci()
    d = guvenli(c.durum) or {}
    if d.get("mod") not in ("DERS", "SINAV", "KAYIT"):
        kod = ders_secimi("sin_ders")
        bas = baslangic_secimi("sin", d)
        a, b = st.columns(2)
        satir = a.number_input("Sıra sayısı (satır)", 1, 26, 6, key="sin_satir")
        sutun = b.number_input("Sıradaki koltuk (sütun)", 1, 30, 8, key="sin_sutun")
        yetersiz = False
        if kod:
            n = next((x["ogrenci"] for x in guvenli(c.dersler) or [] if x["kod"] == kod), 0)
            yetersiz = n > satir * sutun
            if yetersiz:
                st.warning(f"Koltuk yetersiz: {n} öğrenci, {satir * sutun} koltuk. Sınav başlatılamaz; "
                           f"salonu en az {n} koltuk olacak şekilde büyütün.")
            else:
                st.caption(f"{n} öğrenci · {satir * sutun} koltuk")
        st.caption("Başlangıç en fazla **30 dk sonrası** olabilir; giriş başlangıçtan 15 dk önce açılır.")
        if st.button("Sınavı başlat", type="primary", key="sin_baslat", disabled=yetersiz) and kod:
            komut_ve_yenile(guvenli(c.sinav_baslat, kod, f"{bas:%Y-%m-%d %H:%M}", int(satir), int(sutun)))
    elif d.get("mod") != "SINAV":
        st.warning(f"Cihaz şu an {d.get('mod')} modunda.")

    @st.fragment(run_every=1.0)
    def canli():
        c = istemci()
        d = guvenli(c.durum) or {}
        t = guvenli(c.tablo) or {}
        if t.get("tur") != "SINAV":
            return
        o = d.get("oturum") if d.get("mod") == "SINAV" else None
        satirlar = t["satirlar"]
        koltuk = {s["koltuk"]: s["numara"] for s in satirlar if s.get("koltuk")}
        son = max((s for s in satirlar if s.get("saat")), key=lambda s: s["saat"], default=None)
        st.subheader(f"{t['ders']} — {t['baslangic'][:16]} " + ("(giriş açık)" if o else "(son sınav, giriş kapandı)"))
        if o:
            gecen = o["gecen_sn"]
            if gecen < -900:
                kalan = -900 - gecen
                st.info(f"⏳ Parmak izi girişi **{kalan // 60} dk {kalan % 60} sn** sonra açılacak.")
            else:
                st.progress(min(1.0, (gecen + 900) / 1200), text=f"Girişin kapanmasına {max(0, 300 - gecen) // 60} dk "
                                                                  f"{max(0, 300 - gecen) % 60} sn")
        m = st.columns(3)
        m[0].metric("Giren", len(koltuk))
        m[1].metric("Toplam öğrenci", len(satirlar))
        m[2].metric("Salon", f"{t['satir']} × {t['sutun']}")
        sol, sag = st.columns([3, 2])
        with sol:
            st.markdown(g.salon_html(t["satir"], t["sutun"], koltuk, son["koltuk"] if son else None),
                        unsafe_allow_html=True)
        with sag:
            st.dataframe(g.durum_tablosu(satirlar, ["numara", "ad", "soyad", "durum", "koltuk", "saat"]),
                         hide_index=True, width="stretch", height=480)

    canli()


def sayfa_dosyalar():
    st.header("Dosyalar ve raporlar")
    c = istemci()
    kod = ders_secimi("dos_ders")
    if not kod:
        return
    dosyalar = sorted(guvenli(c.dosyalar, kod) or [], reverse=True)
    if not dosyalar:
        st.info("Bu derste dosya yok.")
        return
    ad = st.selectbox("Dosya", dosyalar)
    metin = guvenli(c.dosya, f"/{kod}/{ad}")
    if not metin:
        st.error("Dosya okunamadı.")
        return
    df = g.csv_oku(metin)
    st.dataframe(g.durum_tablosu(df.to_dict("records"), list(df.columns)) if "durum" in df else df,
                 hide_index=True, width="stretch")
    a, b = st.columns(2)
    taban = f"{kod}_{ad.rsplit('.', 1)[0]}"
    a.download_button("⬇ CSV indir", df.to_csv(index=False, sep=";").encode("utf-8-sig"), f"{taban}.csv", "text/csv")
    b.download_button("⬇ Excel indir", g.excel_bayt(df), f"{taban}.xlsx",
                      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    if ad == "devamsizlik.csv":
        df["toplam_devamsizlik"] = df["toplam_devamsizlik"].astype(float)
        st.subheader("Toplam devamsızlık")
        st.bar_chart(df.set_index("numara")["toplam_devamsizlik"])


if "bildirim" in st.session_state:   # komut_ve_yenile'den kalan sonuç
    komut_sonucu(st.session_state.pop("bildirim"))

{"Genel bakış": sayfa_genel, "Dersler": sayfa_dersler, "Kayıt Modu": sayfa_kayit, "Ders Yoklama": sayfa_yoklama,
 "Sınav": sayfa_sinav, "Dosyalar ve raporlar": sayfa_dosyalar}[sayfa]()
