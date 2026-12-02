"""eklenenler_donanim_v1.py — son yoklama kuralları: 30. dk'dan sonra erken bitirme (15 dk çıkış), çıkış saati girişi, yalnız çıkış.
Çalıştırma (macOS, proje kökünde): .venv/bin/python Testler/eklenenler_donanim_v1.py
1) Tüm C++ ve Python testleri
2) 40 rastgele derslik simülasyon: cihazın her kararı, burada bağımsız yazılmış kurallarla karşılaştırılır
3) Uçtan uca: sanal cihaz + gerçek Streamlit + Chrome (ders ortasında "elektrik kesintisi" dahil)
Çıktılar: Testler/Çıktılar/Eklenenler/DonanimV1/"""
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
sys.path.insert(0, str(Path(__file__).parents[1] / "Kodlar" / "site"))
import rapor  # noqa: E402
import oled  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from cihaz_istemci import CihazIstemci  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

K = rapor.cikti_klasoru("Eklenenler/DonanimV1")
VERI = Path(__file__).parent / "veri" / "sentetik_ogrenciler.csv"
PROGRAM = str(rapor.FIRMWARE / ".pio/build/sim/program")

# ---------------------------------------------------------------- 1) testler
cpp, _, _ = rapor.pio_test("test_0*")
p = subprocess.run([sys.executable, "-m", "pytest", str(Path(__file__).parent / "python"), "-v", "-p", "no:warnings"],
                   capture_output=True, text=True, cwd=rapor.KOK)
py = {m[1]: m[2] == "PASSED" for m in re.finditer(r"::(\S.*?) (PASSED|FAILED)", p.stdout)}
gecti = {t[0]: t[1] == "GEÇTİ" for t in cpp}
for ad, sonuc in py.items():   # aynı testin bütün örnekleri geçmeli
    gecti[ad.split("[")[0]] = gecti.get(ad.split("[")[0], True) and sonuc
MADDELER = [
    ("Erken bitirme en erken 30. dk; çıkış 15 dk açık (30–45)",
     ["test_erken_bitirme_30_45", "test_erken_bitirme", "test_erken_bitirme_ve_sure_siniri",
      "test_cikis_geri_sayimi_ve_erken_bitirme"]),
    ("Çıkış zaten açıkken erken bitirme: alınanlar kalır, yine 15 dk", ["test_erken_bitirme_pencere_acikken"]),
    ("Elektrik kesilse de 15 dk ve yalnız çıkış kaydı korunur", ["test_cikis_yeniden_baslatma"]),
    ("Ders en az 50 dk olacak şekilde başlatılır (cihaz + site)", ["test_ders_suresi_siniri", "test_cikis_saati_kontrolu"]),
    ("Süre yerine çıkış saati girilir", ["test_cikis_saati_cihaza_gider", "test_cikis_saati_onerisi"]),
    ("Yalnız çıkış okutan → 0,5", ["test_yalniz_cikis", "test_yalniz_cikis_sinirlari", "test_kural_sinirlari",
                                  "test_cikis_akisi_ve_devamsizlik"]),
    ("V3 ve V4 dosyaları yeni sürümde okunur", ["test_eski_dosya_uyumu", "test_v4_dosya_uyumu"]),
]
md_t = rapor.tablo_kaydet([[m, ", ".join(t), "GEÇTİ" if all(gecti.get(x) for x in t) else "KALDI"] for m, t in MADDELER],
                          ["Madde", "Testler", "Durum"], K / "maddeler.csv")
madde_png = [[m, f"{len(t)} test", "GEÇTİ" if all(gecti.get(x) for x in t) else "KALDI"] for m, t in MADDELER]
rapor.tablo_png(madde_png, ["Madde", "Test", "Durum"], K / "maddeler.png", "DonanımV1: maddeler ve testleri",
                durum_sutunu=2, genislikler=[5.6, 0.8, 0.9])

# ---------------------------------------------------------------- 2) rastgele simülasyon
rapor.sim_derle()
SIM = K / "simulasyon"
shutil.rmtree(SIM, ignore_errors=True)
SIM.mkdir()
N = 40
subprocess.run([PROGRAM, "deney", "erken", str(VERI), str(SIM), str(N), "42"], check=True, capture_output=True)
oku = lambda ad: pd.read_csv(SIM / ad, sep=";", dtype={"numara": str})  # noqa: E731
ot, ok, so = oku("oturumlar.csv").set_index("oturum"), oku("okutmalar.csv"), oku("sonuc.csv")
DEV = {("GELDI", True): 0, ("GELDI", False): 0.5, ("GEC_GELDI", True): 0.5, ("GEC_GELDI", False): 1,
       ("YALNIZ_CIKIS", True): 0.5, ("GELMEDI", False): 1}
kontroller = []


def kontrol(ad, kosul, ayrinti=""):
    kontroller.append([ad, "GEÇTİ" if kosul else "KALDI", ayrinti])


def pencere(o):
    """(çıkış açılışı, kapanışı): bağımsız hesap. Erken bitirme kabul edilmesi gerekiyorsa deneme anı + 15 dk."""
    sure = o.sure_dk * 60
    if 1800 <= o.deneme_sn < sure:
        return min(sure - 900, o.deneme_sn), o.deneme_sn + 900
    return sure - 900, sure + 600


beklenen_kabul = (ot.deneme_sn >= 1800) & (ot.deneme_sn < ot.sure_dk * 60)
kontrol("S1 Erken bitirme yalnız 30. dk ile planlanan bitiş arasında kabul edildi",
        (beklenen_kabul == (ot.kabul == 1)).all() and (~beklenen_kabul).any(),
        f"{int(ot.kabul.sum())} kabul; {int((ot.deneme_sn < 1800).sum())} çok erken, "
        f"{int((ot.deneme_sn >= ot.sure_dk * 60).sum())} bitişten sonra ret")
fark = [o.kapanis_sn - pencere(o)[1] for o in ot.itertuples()]
kontrol("S2 Oturum erken bitirmede 15 dk, normal derste bitişten 10 dk sonra kapandı",
        all(0 <= f <= 2 for f in fark), f"{N} oturum, en çok {max(fark)} sn fark")

hatali, son_durum = 0, {}
for r in ok.itertuples():
    o = ot.loc[r.oturum]
    ac, kapan = pencere(o)
    if o.kabul == 0 or r.gecen_sn < o.deneme_sn:      # erken bitirilmeden önceki okutmalar plana göre
        ac, kapan = (o.sure_dk - 15) * 60, (o.sure_dk + 10) * 60
    giris, cikis = son_durum.get((r.oturum, r.numara), (None, False))
    acik = ac <= r.gecen_sn < kapan
    if cikis:
        bek = "ZATEN_CIKTI"
    elif giris:
        bek = "CIKIS_ALINDI" if acik else "ZATEN_VAR"
    elif r.gecen_sn < 1800:
        bek = "GELDI" if r.gecen_sn < 900 else "GEC_GELDI"
    else:
        bek = "YALNIZ_CIKIS" if acik else "KAPALI"
    hatali += bek != r.durum
    if bek in ("GELDI", "GEC_GELDI"):
        giris = bek
    if bek in ("CIKIS_ALINDI", "YALNIZ_CIKIS"):
        cikis = True
    son_durum[(r.oturum, r.numara)] = (giris, cikis)
say = ok.durum.value_counts()
kontrol("S3 Her okutmanın kararı beklenenle aynı", hatali == 0, f"{len(ok)} okutma, {hatali} hata")
kontrol("S4 Yedi karar türünün hepsi denendi", set(say.index) == {"GELDI", "GEC_GELDI", "ZATEN_VAR", "CIKIS_ALINDI",
                                                                "ZATEN_CIKTI", "YALNIZ_CIKIS", "KAPALI"},
        f"en az görülen: {say.index[-1]} ({say.iloc[-1]})")
hatali = 0
for r in so.itertuples():
    giris, cikis = son_durum.get((r.oturum, r.numara), (None, False))
    d = giris or ("YALNIZ_CIKIS" if cikis else "GELMEDI")
    hatali += d != r.durum or DEV[(d, cikis)] != r.devamsizlik
kontrol("S5 Kapanıştaki durum ve devamsızlık beklenenle aynı", hatali == 0, f"{len(so)} öğrenci-ders, {hatali} hata")
yc = so[so.durum == "YALNIZ_CIKIS"]
kontrol("S6 Yalnız çıkış okutan herkes 0,5 aldı; giriş saati yok", len(yc) > 0 and (yc.devamsizlik == 0.5).all()
        and yc.giris_sn.isna().all() and yc.cikis_sn.notna().all(), f"{len(yc)} kayıt")
dv = pd.read_csv(SIM / "cihaz/BLM4021/devamsizlik.csv", sep=";", dtype={"numara": str}).set_index("numara")
top = so.groupby("numara").devamsizlik.sum()
kontrol("S7 devamsizlik.csv toplamları doğru; geldi + geç + gelmedi + yalnız çıkış = ders sayısı",
        all(abs(dv.toplam_devamsizlik[n] - top[n]) < 1e-9 for n in top.index)
        and (dv.geldi + dv.gec_geldi + dv.gelmedi + dv.yalniz_cikis == N).all()
        and dv.yalniz_cikis.sum() == len(yc), f"{len(dv)} öğrenci")
md_k = rapor.tablo_kaydet(kontroller, ["Kontrol", "Durum", "Ayrıntı"], K / "simulasyon_kontrolleri.csv")
rapor.tablo_png(kontroller, ["Kontrol", "Durum", "Ayrıntı"], K / "simulasyon_kontrolleri.png",
                f"{N} rastgele ders: cihazın kararları ve bağımsız hesap", durum_sutunu=1, genislikler=[8, 0.9, 4.4])
shutil.rmtree(SIM / "cihaz")   # günlük dosyaları kalabalık; özet CSV'ler yeterli

# ---------------------------------------------------------------- 3) uçtan uca
SIMK = K / "_sim_cihaz"
shutil.rmtree(SIMK, ignore_errors=True)
SP, WP = 8103, 8517


def cihaz_ac(saat, hazir):
    s = subprocess.Popen([PROGRAM, "--port", str(SP), "--klasor", str(SIMK), "--saat", saat]
                         + (["--hazir", str(VERI)] if hazir else []), stdout=subprocess.DEVNULL)
    for _ in range(100):
        if c.bagli_mi():
            return s
        time.sleep(0.1)
    raise RuntimeError("sanal cihaz açılmadı")


c = CihazIstemci(f"http://127.0.0.1:{SP}")
sim = cihaz_ac("2026-12-04 12:58", True)
web = subprocess.Popen([sys.executable, "-m", "streamlit", "run", str(rapor.KOK / "Kodlar/site/app.py"),
                        "--server.headless", "true", "--server.port", str(WP), "--browser.gatherUsageStats", "false"],
                       env={**os.environ, "CIHAZ_ADRES": f"http://127.0.0.1:{SP}"},
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
adimlar = []


def adim(ad, kosul, ayrinti=""):
    adimlar.append([ad, "GEÇTİ" if kosul else "KALDI", ayrinti])


def saate_git(hedef):
    simdi = dt.datetime.strptime(c.durum()["saat"], "%Y-%m-%d %H:%M:%S")
    c.zaman_ilerlet(int((dt.datetime.strptime(f"2026-12-04 {hedef}", "%Y-%m-%d %H:%M") - simdi).total_seconds()))
    time.sleep(0.6)


def okut(numara):
    son = c.durum()["son_olay"]
    c.sahte_okut(numara)
    time.sleep(1.8)
    return next((o["durum"] for o in c.olaylar(son) if o["numara"] == numara), None)


OGR = [f"9901100{i}" for i in range(1, 7)]
try:
    time.sleep(3)
    with sync_playwright() as pw:
        tar = pw.chromium.launch(channel="chrome", headless=True)
        sayfa = tar.new_page(viewport={"width": 1440, "height": 1000}, color_scheme="dark")

        def ac(bekle):
            sayfa.goto(f"http://localhost:{WP}/?sayfa=Ders Yoklama")
            sayfa.wait_for_selector(f"text={bekle}", timeout=30000)
            sayfa.wait_for_timeout(1500)

        def cek(ad, yukseklik=1000):
            sayfa.wait_for_timeout(1200)
            sayfa.screenshot(path=str(K / ad), clip={"x": 0, "y": 0, "width": 1440, "height": yukseklik})

        def saat_yaz(etiket, saat):
            sayfa.get_by_role("spinbutton", name=f"saat, {etiket}").click()
            sayfa.keyboard.type(saat.replace(":", ""), delay=120)
            sayfa.keyboard.press("Enter")
            sayfa.keyboard.press("Tab")
            sayfa.wait_for_timeout(1500)

        baslat = sayfa.get_by_role("button", name="Yoklamayı başlat")
        CIKIS = "Çıkış saati (ders bitişi)"
        ac(CIKIS)
        adim("Formda süre kutusu yok, çıkış saati var; öneri 13:00–13:50",
             sayfa.get_by_text("Ders süresi (dakika").count() == 0 and sayfa.get_by_text("13:00–13:50").count() > 0
             and baslat.is_enabled())
        cek("1_form_cikis_saati.png", 900)
        saat_yaz(CIKIS, "13:40")
        adim("13:00–13:40 (40 dk): hata yazıyor, başlatma düğmesi pasif",
             sayfa.get_by_text("Ders en az").count() > 0 and baslat.is_disabled())
        cek("2_kisa_ders_ret.png", 900)
        saat_yaz(CIKIS, "12:30")
        adim("Çıkış saati (12:30) başlangıçtan önce: hata yazıyor, düğme pasif",
             sayfa.get_by_text("başlangıçtan (13:00) önce").count() > 0 and baslat.is_disabled())
        cek("3_cikis_once_ret.png", 900)
        r = c.yoklama_baslat("BLM4021", "2026-12-04 13:00", 40)
        adim("Siteyi atlayıp doğrudan gönderilen 40 dk'yı cihaz da reddediyor", not r["ok"], r["mesaj"])
        saat_yaz(CIKIS, "13:50")
        baslat.click()
        sayfa.wait_for_selector("text=Yoklama açık", timeout=15000)
        o = c.durum()["oturum"]
        adim("13:00–13:50 (tam 50 dk) siteden başlatıldı", o["sure_dk"] == 50, f"{o['baslangic'][11:16]}–{o['bitis'][11:16]}")

        saate_git("13:02")
        g1 = [okut(n) for n in OGR[:2]]
        saate_git("13:20")
        g2 = [okut(n) for n in OGR[2:4]]
        adim("Girişler: 2 geldi, 2 geç geldi", g1 == ["GELDI"] * 2 and g2 == ["GEC_GELDI"] * 2)
        saate_git("13:28")
        r = c.ders_erken_bitir()
        adim("28. dakikada erken bitirme reddedildi", not r["ok"], r["mesaj"])
        ac("Geç geldi süresi")
        sayfa.get_by_text("Dersi erken bitir", exact=True).first.click()
        cek("4_30dk_oncesi.png")
        saate_git("13:30")
        ac("Giriş kapandı, ders sürüyor")
        adim("30. dk: girişi olmayanın okutması (çıkış kapalıyken) kabul edilmiyor", okut(OGR[4]) == "KAPALI",
             " / ".join(c.durum()["ekran"]["satirlar"]))
        sayfa.get_by_text("Dersi erken bitir", exact=True).first.click()
        sayfa.wait_for_timeout(800)
        sayfa.get_by_text("Dersi şimdi bitirmek istiyorum").click()
        sayfa.wait_for_timeout(1500)
        cek("5_30dk_sonrasi.png")
        sayfa.get_by_role("button", name="Dersi erken bitir").click()
        sayfa.wait_for_selector("text=ÇIKIŞ OKUTMASI AÇIK", timeout=15000)
        o = c.durum()["oturum"]
        adim("Siteden 30. dakikada bitirildi: çıkış hemen açıldı, 15 dk açık",
             o["cikis_acik"] and o["kapanis_sn"] - o["bitis_sn"] == 900 and 1800 <= o["bitis_sn"] < 1860,
             f"bitiş {o['bitis'][11:]}, çıkış {o['cikis_acilis_sn'] // 60}–{o['kapanis_sn'] // 60}. dk")
        adim("Çıkış: 1 geldi ve 1 geç gelen okuttu", [okut(OGR[0]), okut(OGR[2])] == ["CIKIS_ALINDI"] * 2)
        adim("Girişi olmayan okuttu → yalnız çıkış; ikinci okutması sayılmadı",
             [okut(OGR[4]), okut(OGR[4])] == ["YALNIZ_CIKIS", "ZATEN_CIKTI"])
        cek("6_cikis_acik.png")
        once, kapanis = c.durum()["saat"], c.durum()["oturum"]["kapanis_sn"]
        sim.kill()
        sim.wait()
        sim = cihaz_ac(once, False)   # aynı klasörle yeniden açılış
        d = c.durum()
        adim("Elektrik kesintisi: oturum, 15 dk'lık süre ve yalnız çıkış kaydı korundu",
             d["mod"] == "DERS" and d["oturum"]["kapanis_sn"] == kapanis and d["oturum"]["yalniz_cikis"] == 1
             and d["oturum"]["cikan"] == 3)
        saate_git("13:43")   # eski kurala göre (+10 dk) 13:40'ta kapanırdı
        adim("Bitişten 13 dk sonra hâlâ açık (eski kural 10 dk idi)",
             c.durum()["mod"] == "DERS" and c.durum()["oturum"]["cikis_acik"], c.durum()["saat"][11:])
        saate_git("13:46")
        adim("15 dk dolunca oturum kendiliğinden kapandı", c.durum()["mod"] == "BEKLEME", c.durum()["saat"][11:])
        sonuc = {s["numara"]: s for s in c.tablo()["satirlar"]}
        dev = [sonuc[n]["devamsizlik"] for n in OGR]
        adim("Devamsızlıklar: 0 / 0,5 / 0,5 / 1 / 0,5 (yalnız çıkış) / 1 (hiç okutmadı)",
             dev == [0, 0.5, 0.5, 1, 0.5, 1], str(dev))
        csv = c.dosya("/BLM4021/devamsizlik.csv")
        adim("devamsizlik.csv'de yalniz_cikis sütunu var",
             csv.split("\n")[0].endswith(";yalniz_cikis")
             and any(s.startswith(OGR[4]) and s.endswith(";0.5;1;0;0;0;0;1") for s in csv.split("\n")))
        sayfa.set_viewport_size({"width": 1440, "height": 1300})
        ac("Son yoklama")
        sayfa.get_by_role("heading", name="Son yoklama").scroll_into_view_if_needed()
        cek("7_sonuc.png", 1300)
        adim("Sitede hata kutusu yok", sayfa.locator("[data-testid=stException]").count() == 0)
        tar.close()
finally:
    for pr in (web, sim):
        pr.terminate()
        pr.wait()
    shutil.rmtree(SIMK, ignore_errors=True)
md_a = rapor.tablo_kaydet(adimlar, ["Adım", "Durum", "Ayrıntı"], K / "senaryo.csv")
rapor.tablo_png(adimlar, ["Adım", "Durum", "Ayrıntı"], K / "senaryo.png",
                "Uçtan uca deneme (sanal cihaz + gerçek site)", durum_sutunu=1, genislikler=[6.2, 0.9, 6.8])

# ---------------------------------------------------------------- 4) grafikler ve ekranlar
# Zaman şeması: 50 dk'lık ders, üç durum
fig, ax = plt.subplots(figsize=(11, 3.4))
CK = "#84b9f3"
SATIR = [("Normal (bitiş 50)", [(30, 35, "#d9d9d9", ""), (35, 60, CK, "ÇIKIŞ 35–60")], 50),
         ("30. dk'da bitirildi", [(30, 45, CK, "ÇIKIŞ 30–45")], 30),
         ("40. dk'da bitirildi", [(30, 35, "#d9d9d9", ""), (35, 55, CK, "ÇIKIŞ 35–55")], 40)]
for y, (ad, dilim, bitis) in enumerate(SATIR):
    for a, b, renk, m in [(-15, 15, rapor.DURUM["iyi"], "GELDİ"), (15, 30, rapor.DURUM["uyari"], "GEÇ GELDİ")] + dilim:
        ax.barh(y, b - a, left=a, color=renk, edgecolor="white", lw=2, height=0.5)
        x = (max(a, bitis) + b) / 2 if m.startswith("ÇIKIŞ 35–55") else (a + min(b, bitis)) / 2 if m.startswith("ÇIKIŞ 35–60") else (a + b) / 2
        ax.text(x, y, m, ha="center", va="center", fontsize=9, color="#111111")
    ax.plot([bitis, bitis], [y - 0.36, y + 0.36], color=rapor.MUREKKEP, lw=2)
    ax.text(bitis, y - 0.39, "ders bitişi", ha="center", va="bottom", fontsize=8)
ax.set_yticks(range(3))
ax.set_yticklabels([s[0] for s in SATIR])
ax.set_ylim(2.5, -0.7)
ax.grid(False)
ax.set_xticks([-15, 0, 15, 30, 35, 40, 45, 50, 55, 60])
ax.set_xlabel("başlangıçtan itibaren dakika (gri: giriş kapalı, çıkış henüz açılmadı)")
ax.set_title("50 dk'lık derste giriş ve çıkış süreleri", loc="left", fontsize=10)
fig.savefig(K / "zaman_semasi.png")
plt.close(fig)

# Simülasyon: her dersin çıkış penceresi ve alınan çıkışlar
sira = ot.sort_values("bitis_sn").index.tolist()
yer = {k: i for i, k in enumerate(sira)}
fig, ax = plt.subplots(figsize=(11, 7.5))
for k in sira:
    o = ot.loc[k]
    ac_, kp = pencere(o)
    ax.barh(yer[k], (kp - ac_) / 60, left=ac_ / 60, color="#dcebfb", height=0.8)
ax.scatter(ot.bitis_sn / 60, [yer[k] for k in ot.index], marker="|", s=90, color=rapor.MUREKKEP, lw=2, zorder=4,
           label="ders bitişi")
for d, renk, isaret, ad in [("CIKIS_ALINDI", rapor.KATEGORIK[0], "o", "çıkış alındı (girişi var)"),
                            ("YALNIZ_CIKIS", "#b4590a", "D", "yalnız çıkış (girişi yok, 0,5)"),
                            ("KAPALI", rapor.IKINCIL, "x", "kabul edilmedi (giriş kapalı, çıkış açık değil)")]:
    g = ok[ok.durum == d]
    ax.scatter(g.gecen_sn / 60, [yer[k] for k in g.oturum], s=30, marker=isaret, color=renk, zorder=3,
               **({"lw": 1.2} if isaret == "x" else {"edgecolor": "white", "lw": 0.8}), label=f"{ad}: {len(g)}")
ax.axvline(30, color=rapor.MUREKKEP, lw=1, ls="--")
ax.text(30.4, -1.6, "30. dk: giriş kapanır, erken bitirme açılır", fontsize=8, va="center")
ax.set_ylim(N, -2.6)
ax.set_yticks([])
ax.set_ylabel(f"{N} ders (bitiş anına göre sıralı)")
ax.set_xlabel("başlangıçtan itibaren dakika (açık mavi: çıkış okutmasının açık olduğu süre)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=2, fontsize=8)
ax.set_title("Rastgele simülasyon: 30. dakikadan sonraki okutmalar", loc="left", fontsize=10)
fig.savefig(K / "simulasyon_pencereler.png")
plt.close(fig)

ekr = [("a.png", ["DERS BİTTİ", "BLM4021", "Çıkış okutun", "13:45'e kadar"], "MAVI", "iki kısa", "Ders 13:30'da bitirildi"),
       ("b.png", ["Ayşe Demir", "99011002", "ÇIKIŞ ALINDI", "13:33"], "YESIL", "", "Girişi olan öğrenci"),
       ("c.png", ["Mustafa Çelik", "Girişiniz yok", "YALNIZ ÇIKIŞ (0,5)", "13:34"], "SARI", "iki kısa",
        "Girişi olmayan öğrenci"),
       ("d.png", ["Mustafa Çelik", "Giriş kapandı", "Çıkış 13:35'de", "13:32"], "KIRMIZI", "ALARM",
        "Çıkış açılmadan (normal ders)")]
for f, s, led, bip, bas in ekr:
    oled.ekran(s, K / f, led=led, bip=bip, baslik=bas)
oled.ekranlar_yan_yana([K / e[0] for e in ekr], K / "oled_ekranlari.png")
for e in ekr:
    (K / e[0]).unlink()

kural = rapor.tablo_kaydet([["Geldi", "0", "0,5"], ["Geç geldi", "0,5", "1"], ["Girişi yok", "**0,5** (yeni)", "1"]],
                           ["Giriş", "Çıkış okuttu", "Çıkış okutmadı"], K / "devamsizlik_kurali.csv")
resimler = [("1_form_cikis_saati", "Süre yerine çıkış saati"), ("2_kisa_ders_ret", "50 dk'dan kısa ders: düğme pasif"),
            ("3_cikis_once_ret", "Çıkış saati başlangıçtan önce: düğme pasif"),
            ("4_30dk_oncesi", "30. dk'dan önce: erken bitirme kapalı"),
            ("5_30dk_sonrasi", "30. dk'dan sonra: erken bitirme açık"),
            ("6_cikis_acik", "Erken bitirildi: 15 dk çıkış; yalnız çıkış okutan öğrenci"),
            ("7_sonuc", "Kapanıştan sonra sonuç")]
cs, ps = sum(t[1] == "GEÇTİ" for t in cpp), sum(py.values())
rapor.rapor_yaz(K, "DonanımV1", [
    f"Testler: C++ **{cs}/{len(cpp)}**, Python **{ps}/{len(py)}**. Simülasyon kontrolleri: "
    f"**{sum(x[1] == 'GEÇTİ' for x in kontroller)}/{len(kontroller)}**. Uçtan uca: "
    f"**{sum(x[1] == 'GEÇTİ' for x in adimlar)}/{len(adimlar)}**. Bu sayılar bilgisayardaki testlerdendir. "
    "Gerçek devre denemeleri: [Devre/DEVRE.md](../../../../Devre/DEVRE.md).",
    "## Ne değişti\n"
    "1. **Erken bitirme:** en erken 30. dakikada (eskiden 50). Çıkış hemen açılır ve **15 dk** açık kalır (eskiden 10).\n"
    "2. **50 dk kuralı** yalnız dersi başlatırken geçerlidir. Siteden süre yerine **çıkış saati** girilir; aradaki süreyi "
    "hem site hem cihaz kontrol eder.\n"
    "3. **Yalnız çıkış:** girişi olmayıp çıkış okutan 0,5 devamsızlık alır (eskiden okutması reddedilir, 1 alırdı).",
    f"## Devamsızlık\n{kural}\n![zaman](zaman_semasi.png)",
    f"## Maddeler ve testleri\n{md_t}\n![maddeler](maddeler.png)",
    f"## Rastgele simülasyon ({N} ders, 30 öğrenci)\nDers süresi (50/60/90/110 dk), erken bitirme anı ve okutmalar "
    f"rastgeledir. Beklenen sonuçlar Python'da bağımsız hesaplanır.\n\n{md_k}\n![kontroller](simulasyon_kontrolleri.png)"
    "\n\n![pencereler](simulasyon_pencereler.png)",
    f"## Uçtan uca deneme\n{md_a}\n![senaryo](senaryo.png)",
    "## Cihaz ekranları (çizim)\n![oled](oled_ekranlari.png)",
    "## Site ekran görüntüleri\n" + "\n".join(f"### {b}\n![]({a}.png)" for a, b in resimler)])
print(f"C++ {cs}/{len(cpp)}  Python {ps}/{len(py)}")
for x in madde_png + kontroller + adimlar:
    print(x)
