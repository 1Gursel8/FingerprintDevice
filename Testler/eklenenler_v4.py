"""eklenenler_v4.py — Sürüm 4 (dal DonanımsızV4): çıkış okutması, erken bitirme, Excel içe aktarma.
NOT: V4 kurallarına göredir; yalnız DonanımsızV4 dalında çalıştırılır. Yeni kurallar: eklenenler_donanim_v1.py
Çalıştırma (macOS, proje kökünde): .venv/bin/python Testler/eklenenler_v4.py
Sanal cihaz + gerçek Streamlit + Chrome: örnek Excel dosyaları siteye yüklenir, parmaklar kaydedilir, ders baştan
sona (giriş, çıkış, erken bitirme, otomatik kapanış) yürütülür. Çıktılar: Testler/Çıktılar/Eklenenler/V4/"""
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
import matplotlib.pyplot as plt  # noqa: E402
from cihaz_istemci import CihazIstemci  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

K = rapor.cikti_klasoru("Eklenenler/V4")
ORNEK = rapor.KOK / "WindowsKurulum" / "ornek_excel"

# 1) testler
cpp, _, _ = rapor.pio_test("test_0*")
p = subprocess.run([sys.executable, "-m", "pytest", str(Path(__file__).parent / "python"), "-v", "-p", "no:warnings"],
                   capture_output=True, text=True, cwd=rapor.KOK)
py = {m[1]: m[2] == "PASSED" for m in re.finditer(r"::(\S.*?) (PASSED|FAILED)", p.stdout)}
gecti = {t[0]: t[1] == "GEÇTİ" for t in cpp} | {k.split("[")[0]: v for k, v in py.items()}
MADDELER = [
    ("Çıkış penceresi (bitiş −15 … +10 dk)", ["test_cikis_sinirlari", "test_ders_senaryosu", "test_cikis_akisi_ve_devamsizlik"]),
    ("Devamsızlık: geldi 0/0,5 · geç 0,5/1 · gelmedi 1", ["test_cikis_devamsizlik_tablosu", "test_cikis_akisi_ve_devamsizlik"]),
    ("30. dk'da yalnız giriş kapanır; oturum bitişten 10 dk sonra kapanır", ["test_ders_senaryosu", "test_otomatik_kapanis_ve_devamsizlik"]),
    ("Ders süresi en az 50 dk", ["test_ders_suresi_siniri", "test_yoklama_formu_sureyi_gonderir"]),
    ("Dersi erken bitirme (en erken 50. dk)", ["test_erken_bitirme", "test_erken_bitirme_ve_sure_siniri", "test_cikis_geri_sayimi_ve_erken_bitirme"]),
    ("Elektrik kesintisi, gece yarısı, eski sürüm dosyaları", ["test_cikis_yeniden_baslatma", "test_gece_yarisi_yeniden_baslatma", "test_eski_dosya_uyumu"]),
    ("Derste 'Oturumu bitir' onay ister", ["test_oturumu_bitir_derste_onay_ister"]),
    ("Excel içe aktarma (biçimler, bozuk dosya, Windows CSV)", ["test_excel_bicimleri", "test_bozuk_dosya_ve_windows_csv", "test_ornek_dosyalar"]),
    ("10 + 5 kişilik liste: ortak öğrenciler tek parmak iziyle", ["test_once_10_kaydedilir_sonra_5_yuklenir", "test_iki_liste_once_yuklenir_sonra_kaydedilir", "test_5_kisilik_derste_yoklama"]),
]
tablo = [[m, ", ".join(t), "GEÇTİ" if all(gecti.get(x) for x in t) else "KALDI"] for m, t in MADDELER]
md_t = rapor.tablo_kaydet(tablo, ["Madde", "Testler", "Durum"], K / "maddeler.csv")

# 2) uçtan uca
rapor.sim_derle()
SIMK = K / "_sim_cihaz"
shutil.rmtree(SIMK, ignore_errors=True)
SP, WP = 8101, 8515
sim = subprocess.Popen([str(rapor.FIRMWARE / ".pio/build/sim/program"), "--port", str(SP), "--klasor", str(SIMK),
                        "--saat", "2026-12-04 12:58"], stdout=subprocess.DEVNULL)   # --hazir YOK: boş cihaz
web = subprocess.Popen([sys.executable, "-m", "streamlit", "run", str(rapor.KOK / "Kodlar/site/app.py"),
                        "--server.headless", "true", "--server.port", str(WP), "--browser.gatherUsageStats", "false"],
                       env={**os.environ, "CIHAZ_ADRES": f"http://127.0.0.1:{SP}"},
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
c = CihazIstemci(f"http://127.0.0.1:{SP}")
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


try:
    for _ in range(100):
        if c.bagli_mi():
            break
        time.sleep(0.1)
    time.sleep(3)
    with sync_playwright() as pw:
        tar = pw.chromium.launch(channel="chrome", headless=True)
        sayfa = tar.new_page(viewport={"width": 1440, "height": 1000}, color_scheme="dark")

        def ac(ad, bekle):
            sayfa.goto(f"http://localhost:{WP}/?sayfa={ad}")
            sayfa.wait_for_selector(f"text={bekle}", timeout=30000)
            sayfa.wait_for_timeout(1500)

        def cek(ad):
            sayfa.wait_for_timeout(1200)
            sayfa.screenshot(path=str(K / ad))

        def excel_yukle(kod, ad, dosya, n, resim):
            ac("Dersler", "Ders ekle / öğrenci listesi yükle")
            sayfa.get_by_role("textbox", name="Ders kodu").fill(kod)
            sayfa.get_by_role("textbox", name="Ders adı").fill(ad)
            sayfa.locator("input[type=file]").set_input_files(str(ORNEK / dosya))
            sayfa.get_by_test_id("stFileChip").wait_for(timeout=15000)   # uzun dosya adı kısaltılarak gösterilir
            sayfa.wait_for_timeout(1000)
            sayfa.get_by_role("button", name="Dersi kaydet").click()
            sayfa.wait_for_selector(f"text={n} öğrenci okundu", timeout=15000)
            sayfa.get_by_text(f"{n} öğrenci okundu").scroll_into_view_if_needed()
            cek(resim)

        excel_yukle("BLM4021", "Gömülü Sistemler", "ogrenci_listesi_10.xlsx", 10, "1_excel_10.png")
        adim("10 kişilik Excel siteden yüklendi", len(c.ogrenciler("BLM4021")) == 10)
        c.komut("hiz", deger=8)
        c.kayit_baslat("BLM4021")
        n = 0
        while (k := c.durum()["kayit"])["adim"] != "BITTI" and n < 60:
            c.sahte_okut(k["numara"])
            time.sleep(0.4)
            n += 1
        c.komut("kayit_bitir")
        c.komut("hiz", deger=1)
        adim("10 öğrencinin parmağı kaydedildi", c.durum()["sablon"] == 10, f"{n} okutma")
        excel_yukle("BLM3011", "Mikroişlemciler", "ogrenci_listesi_5.xlsx", 5, "2_excel_5.png")
        ortak = c.ogrenciler("BLM3011")
        adim("5 kişilik Excel yüklendi: 5'i de okutmasız tanınıyor", len(ortak) == 5 and all(o["kayitli"] for o in ortak)
             and c.durum()["sablon"] == 10, f"sensörde hâlâ {c.durum()['sablon']} parmak izi")
        liste = sayfa.get_by_test_id("stMain").get_by_role("combobox").first
        liste.scroll_into_view_if_needed()   # tıklama sırasında sayfa kayarsa açılır liste kapanıyor
        sayfa.wait_for_timeout(500)
        liste.click()
        sayfa.get_by_role("option", name=re.compile("BLM3011")).click()
        sayfa.wait_for_timeout(1200)
        sayfa.get_by_text("Öğrenciler", exact=True).scroll_into_view_if_needed()
        cek("3_ortak_ogrenciler.png")

        saate_git("13:00")
        ac("Ders Yoklama", "Ders süresi")
        cek("4_yoklama_formu.png")
        r = c.yoklama_baslat("BLM4021", "2026-12-04 13:05", 90)
        adim("90 dk'lık ders başlatıldı", r["ok"], r["mesaj"])
        g1 = [okut(f"9902000{i}") for i in (1, 2, 3)]
        saate_git("13:22")
        g2 = [okut(f"9902000{i}") for i in (4, 5)]
        adim("Girişler: 3 geldi, 2 geç", g1 == ["GELDI"] * 3 and g2 == ["GEC_GELDI"] * 2)
        saate_git("13:40")
        adim("30. dk'dan sonra oturum açık, gelen kabul edilmiyor", c.durum()["mod"] == "DERS" and okut("99020006") == "KAPALI")
        adim("Çıkış açılmadan okutma çıkış sayılmıyor", okut("99020001") == "ZATEN_VAR")
        adim("50. dk'dan önce erken bitirme reddedildi", not c.ders_erken_bitir()["ok"])
        ac("Ders Yoklama", "Giriş kapandı, ders sürüyor")
        sayfa.get_by_text("Dersi erken bitir", exact=True).first.click()
        cek("5_ders_suruyor.png")
        saate_git("14:00")   # 55. dk: planlanan bitiş 14:35, erken bitirilebilir
        ac("Ders Yoklama", "Giriş kapandı, ders sürüyor")
        sayfa.get_by_text("Dersi erken bitir", exact=True).first.click()
        sayfa.wait_for_timeout(800)
        sayfa.get_by_text("Dersi şimdi bitirmek istiyorum").click()
        sayfa.wait_for_timeout(1500)
        sayfa.get_by_role("button", name="Dersi erken bitir").click()
        sayfa.wait_for_selector("text=ÇIKIŞ OKUTMASI AÇIK", timeout=15000)
        adim("Siteden erken bitirildi, çıkış hemen açıldı", c.durum()["oturum"]["cikis_acik"], c.durum()["oturum"]["bitis"])
        adim("Çıkış okutmaları (2 geldi, 1 geç)", [okut(f"9902000{i}") for i in (1, 2, 4)] == ["CIKIS_ALINDI"] * 3)
        cek("6_cikis_acik.png")
        saate_git("14:12")
        dev = {s["numara"][-2:]: s.get("devamsizlik") for s in c.tablo()["satirlar"]}
        adim("Bitişten 10 dk sonra oturum kendiliğinden kapandı", c.durum()["mod"] == "BEKLEME")
        adim("Devamsızlıklar: 0, 0, 0,5 (geldi/çıkışsız), 0,5, 1 (geç/çıkışsız), 1 (gelmedi)",
             [dev[x] for x in ("01", "02", "03", "04", "05", "06")] == [0, 0, 0.5, 0.5, 1, 1], str(dev))
        ac("Ders Yoklama", "Son yoklama")
        sayfa.get_by_role("heading", name="Son yoklama").scroll_into_view_if_needed()
        cek("7_sonuc.png")
        adim("Sitede hata kutusu yok", sayfa.locator("[data-testid=stException]").count() == 0)
        tar.close()
finally:
    for pr in (web, sim):
        pr.terminate()
        pr.wait()
    shutil.rmtree(SIMK, ignore_errors=True)
md_a = rapor.tablo_kaydet(adimlar, ["Adım", "Durum", "Ayrıntı"], K / "senaryo.csv")

# 3) zaman şeması (90 dk'lık ders örneği)
fig, ax = plt.subplots(figsize=(11, 2))
for a, b, renk, m in [(-15, 15, rapor.DURUM["iyi"], "GELDİ"), (15, 30, rapor.DURUM["uyari"], "GEÇ"),
                      (30, 75, "#d9d9d9", "giriş kapalı, ders sürüyor"), (75, 100, "#84b9f3", "ÇIKIŞ OKUTMASI")]:
    ax.barh(0, b - a, left=a, color=renk, edgecolor="white", lw=2, height=0.6)
    ax.text((a + b) / 2, 0, m, ha="center", va="center", fontsize=9)
for x, m in [(0, "başlangıç"), (90, "bitiş"), (100, "oturum\nkapanır")]:
    ax.plot([x, x], [0.3, 0.4], color=rapor.MUREKKEP, lw=1)
    ax.text(x, 0.42, m, ha="center", fontsize=8)
ax.set_ylim(-0.4, 0.75); ax.set_yticks([]); ax.grid(False); ax.spines["left"].set_visible(False)
ax.set_xticks([-15, 0, 15, 30, 50, 75, 90, 100])
ax.set_xlabel("dakika (90 dk'lık ders; erken bitirme en erken 50. dakikada)")
fig.savefig(K / "zaman_semasi.png")
plt.close(fig)

kural = rapor.tablo_kaydet([["Geldi", "0", "0,5"], ["Geç geldi", "0,5", "1"], ["Gelmedi", "—", "1"]],
                           ["Giriş", "Çıkış okuttu", "Çıkış okutmadı"], K / "devamsizlik_kurali.csv")
resimler = [("1_excel_10", "10 kişilik Excel yüklendi"), ("2_excel_5", "5 kişilik Excel yüklendi"),
            ("3_ortak_ogrenciler", "5 öğrenci okutmasız tanınıyor"), ("4_yoklama_formu", "Ders süresi girişi"),
            ("5_ders_suruyor", "Giriş kapandı; 50. dk'dan önce erken bitirme kapalı"),
            ("6_cikis_acik", "Erken bitirildi, çıkış okutması açık"), ("7_sonuc", "Otomatik kapanıştan sonra sonuç")]
rapor.rapor_yaz(K, "Sürüm 4 (dal DonanımsızV4)", [
    f"Testler: C++ **{sum(t[1] == 'GEÇTİ' for t in cpp)}/{len(cpp)}**, Python **{sum(py.values())}/{len(py)}**.",
    f"## Kural\n{kural}\n![zaman](zaman_semasi.png)", f"## Maddeler\n{md_t}",
    f"## Uçtan uca deneme (sanal cihaz + gerçek site)\n{md_a}",
    "## Ekran görüntüleri\n" + "\n".join(f"### {b}\n![]({a}.png)" for a, b in resimler)])
print(f"C++ {sum(t[1] == 'GEÇTİ' for t in cpp)}/{len(cpp)}  Python {sum(py.values())}/{len(py)}")
for x in [[t[0], t[2]] for t in tablo] + adimlar:
    print(x)
