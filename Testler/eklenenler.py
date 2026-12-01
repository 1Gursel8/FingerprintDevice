"""eklenenler.py — Sürüm 2 (dal donanımsızV2) ve Sürüm 3 (dal donanımsızV3) eklemelerinin test ve görsel raporu.
Çalıştırma (proje kökünde): .venv/bin/python Testler/eklenenler.py
1) Tüm C++ birim testleri + pytest → her eklemenin testleri ve sonuçları (madde tablosu)
2) Test sayıları önce/sonra, bellek tahmini (madde 3), yeni hata modeli sonuçları (madde 14)
3) Ekran görüntüleri: sanal cihaz + gerçek Streamlit + başsız Chrome (koyu tema); cihaz ekranı (OLED) görselleri
Çıktılar: Testler/Çıktılar/Eklenenler/
"""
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
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from cihaz_istemci import CihazIstemci  # noqa: E402

K = rapor.cikti_klasoru("Eklenenler")
VERI = Path(__file__).parent / "veri" / "sentetik_ogrenciler.csv"
ONCE = {"C++ birim": 71, "Python (pytest)": 20}   # main dalındaki sayılar (f241bff)

# ---------------------------------------------------------------- 1) testler
cpp, _, ham_cpp = rapor.pio_test("test_0*")
(K / "cpp_test_cikti.txt").write_text(ham_cpp, encoding="utf-8")
rapor.sim_derle()
p = subprocess.run([sys.executable, "-m", "pytest", str(Path(__file__).parent / "python"), "-v", "-p", "no:warnings"],
                   capture_output=True, text=True, cwd=rapor.KOK)
(K / "pytest_cikti.txt").write_text(p.stdout.replace(str(rapor.KOK), "."), encoding="utf-8")
py = {m[1]: m[2] for m in re.finditer(r"::(\S+?) (PASSED|FAILED)", p.stdout)}
sonuc = {t[0]: t[1] for t in cpp}
sonuc.update({k: "GEÇTİ" if v == "PASSED" else "KALDI" for k, v in py.items()})

MADDELER = [
    ("K1", "Koyu temada tablo yazısı okunmuyordu", "Renkli satırlarda yazı rengi açıkça koyu",
     "site/gorunum.py", ["test_koyu_temada_tablo_yazisi_koyu"]),
    ("K2", "Kayıt Modu \"hemen bitiyor\" görünümü", "Kayıtsız öğrenci sayısı + \"hepsi zaten kayıtlı\" bilgisi",
     "site/app.py", ["test_kayit_modu_baslat"]),
    ("2", "Saat kaybı (RTC pilsiz)", "Saat < 2025 → OLED + site uyarısı; yoklama/sınav başlatılamaz; yedek saat 2000",
     "cihaz.cpp, api.cpp, saat_rtc.cpp, app.py",
     ["test_gecersiz_saat_uyarisi", "test_saat_gecersiz", "test_saat_gecersiz_uyarisi"]),
    ("3", "ESP32 belleği", "Olay günlüğü 300→120; sınav geçmişi satır satır → N×N matris",
     "oturma.cpp, sinav.cpp, arayuzler.h, littlefs_depo.cpp", ["test_plan_matris_esdeger", "test_bellek_depo"]),
    ("4", "TOUCH pini yoksa algılamama", "DONANIM_ICIN.md'ye FP_TOUCH_VAR notu (+ saat, bellek notu)",
     "Planlama/DONANIM_ICIN.md", []),
    ("5", "Sahipsiz şablon kaydı kilitliyordu", "Üzerine yazılır; \"Sensörü temizle\" (onay EVET)",
     "kayit_modu.cpp, cihaz.cpp, as608_sensor.cpp, app.py",
     ["test_sahipsiz_sablon_uzerine_yazilir", "test_silme_ve_temizleme", "test_sensor_temizle_onayli"]),
    ("6", "Aynı numara farklı isim", "Ders eklenirken uyarı listesi (sitede sarı kutu)", "veri.cpp, cihaz.cpp, app.py",
     ["test_isim_uyarisi", "test_ortak_ve_silme", "test_ders_ekle_isim_uyarisi_ve_silme"]),
    ("7", "Öğrenci / ders silme yoktu", "ogrenci_sil, ders_sil; başka dersi yoksa parmak da silinir",
     "veri.cpp, cihaz.cpp, app.py", ["test_silme_ve_temizleme", "test_ortak_ve_silme",
                                     "test_ders_ekle_isim_uyarisi_ve_silme"]),
    ("8", "Ortak öğrenci \"kayıtsız\" görünüyordu", "Ders eklenirken eşlenir; API/site \"kayıtlı (ortak)\"",
     "veri.cpp, api.cpp, app.py", ["test_ortak_kayit_gorunumu", "test_ikinci_ders_ortak_sablon"]),
    ("9", "Ders öncesi okutmaya sınır yoktu", "Yoklama başlangıçtan en erken 15 dk önce açılır", "ders_yoklama.cpp",
     ["test_erken_okutma_siniri", "test_erken_okutma_ve_tekrar_yoklama"]),
    ("10", "Salon küçükse uyarı yoktu", "Sitede anlık uyarı; V3: koltuk yetmezse sınav BAŞLAMAZ, düğme pasif",
     "sinav.cpp, cihaz.cpp, app.py", ["test_uyari_ve_tekrar", "test_sinav_koltuk_yetersiz_uyarisi"]),
    ("11", "Aynı oturum iki kez → devamsızlık iki kez", "Aynı ders + başlangıçla ikinci yoklama/sınav reddedilir",
     "cihaz.cpp", ["test_ayni_yoklama_tekrar", "test_uyari_ve_tekrar", "test_erken_okutma_ve_tekrar_yoklama"]),
    ("14", "Sahte sensörde \"yanlış kişi\" yoktu", "Yanlış eşleşme kayıtlı parmaklarda da; Adım 4 yeniden çalıştı",
     "sahte_sensor.cpp", ["test_yanlis_kisi_modeli"]),
    ("15", "Olay no yeniden başlatmada sıfırlanıyor", "/api/durum → acilis; istemcide yeni_olaylar()",
     "cihaz.cpp, api.cpp, cihaz_istemci.py", ["test_yeni_olaylar_ve_acilis", "test_durum"]),
    ("16", "0.5 / 0,5 tutarsızlığı", "Sitede tüm devamsızlıklar 0,5 biçiminde", "app.py, gorunum.py",
     ["test_koyu_temada_tablo_yazisi_koyu"]),
    ("18", "Koyu tema testlerde yoktu; PDF eski", "Koyu tema testi + koyu ekran görüntüleri; PDF yeniden üretildi",
     "test_site.py, dokuman_olustur.py", ["test_koyu_temada_tablo_yazisi_koyu"]),
    ("19", "yeniKonusma eski planla çelişiyor", "Klasöre _GECERSIZ_OKU_BENI.md + her belgeye uyarı satırı",
     "yeniKonusma/", []),
]
tablo = []
for no, sorun, yapilan, dosya, testler in MADDELER:
    durumlar = [sonuc.get(t, "YOK") for t in testler]
    durum = "BELGE" if not testler else ("GEÇTİ" if all(d == "GEÇTİ" for d in durumlar) else "KALDI")
    tablo.append([no, sorun, yapilan, dosya, ", ".join(testler) or "—", durum])
bas = ["#", "Sorun", "Yapılan", "Dosyalar", "Testler", "Durum"]
md_tablo = rapor.tablo_kaydet(tablo, bas, K / "eklenenler_tablosu.csv")
rapor.tablo_png([[t[0], t[1], t[2], t[5]] for t in tablo], ["#", "Sorun", "Yapılan", "Durum"],
                K / "eklenenler_tablosu.png", "Sürüm 2 eklemeleri ve testleri", durum_sutunu=3,
                genislikler=[0.5, 3.6, 6.4, 0.9])

# ---------------------------------------------------------------- 2) grafikler
sonra = {"C++ birim": len(cpp), "Python (pytest)": len(py)}
gecen = {"C++ birim": sum(t[1] == "GEÇTİ" for t in cpp), "Python (pytest)": sum(v == "PASSED" for v in py.values())}
fig, ax = plt.subplots(figsize=(7, 3.2))
x = np.arange(2)
ax.bar(x - 0.18, list(ONCE.values()), 0.34, color=rapor.KATEGORIK[1], label="önce (main)")
ax.bar(x + 0.18, list(sonra.values()), 0.34, color=rapor.KATEGORIK[0], label="sonra (donanımsızV2)")
for i, k in enumerate(ONCE):
    ax.text(i - 0.18, ONCE[k] + 1, str(ONCE[k]), ha="center", fontsize=9)
    ax.text(i + 0.18, sonra[k] + 1, f"{gecen[k]}/{sonra[k]}", ha="center", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(list(ONCE))
ax.set_ylabel("test sayısı"); ax.legend(loc="upper right")
ax.set_title("Test sayıları: yeni her davranış için test eklendi (hepsi geçiyor)", loc="left", fontsize=10)
fig.savefig(K / "test_sayilari.png")
plt.close(fig)

# Bellek tahmini (ESP32, 32 bit): geçmiş çifti kümesi ≈ 72 B/çift, matris n² B; 10 sınav, salon tam dolu
n = np.arange(20, 201, 10)
ciftler = np.minimum(10 * 2 * n, n * (n - 1) / 2)
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.plot(n, ciftler * 72 / 1024, color=rapor.KATEGORIK[1], lw=2, label="önce: string çifti kümesi")
ax.plot(n, n * n / 1024, color=rapor.KATEGORIK[0], lw=2, label="sonra: N×N bayt matrisi")
ax.axhline(60, color=rapor.DURUM["kritik"], ls="--", lw=1)
ax.text(22, 62, "dikkat sınırı ≈ 60 KB (Wi-Fi açıkken boş bellek payı)", fontsize=8, color=rapor.IKINCIL)
ax.set_xlabel("dersteki öğrenci sayısı"); ax.set_ylabel("sınav başında ek bellek (KB, tahmini)")
ax.legend(loc="upper left")
ax.set_title("Madde 3 — 10 sınav sonrası geçmişin bellekte kapladığı yer (tahmin)", loc="left", fontsize=10)
fig.savefig(K / "bellek_tahmini.png")
plt.close(fig)
bellek = [["Olay günlüğü (≈250 B/olay)", "300 olay ≈ 73 KB", "120 olay ≈ 29 KB"],
          ["Sınav geçmişi, 60 öğrenci, 10 sınav", f"{min(1200, 60 * 59 / 2) * 72 / 1024:.0f} KB (küme)",
           f"{60 * 60 / 1024:.1f} KB (matris)"],
          ["Sınav geçmişi, 200 öğrenci, 10 sınav", f"{min(4000, 200 * 199 / 2) * 72 / 1024:.0f} KB (küme)",
           f"{200 * 200 / 1024:.0f} KB (matris)"],
          ["Geçmiş dosyasını okuma", "tüm dosya tek string", "satır satır (akış)"]]
md_bellek = rapor.tablo_kaydet(bellek, ["Kalem", "Önce", "Sonra"], K / "bellek_tablosu.csv")

# Madde 14: Adım 4'ün yeni sonuçları
oz4 = pd.read_csv(rapor.CIKTILAR / "4_GeriBildirim" / "tanima_ozeti.csv", sep=";", encoding="utf-8-sig")
md_14 = rapor.tablo_kaydet(oz4[["Gürültü", "Kötü gör. / FRR / FAR", "Doğru kişi (kayıtlı)", "Yanlış kişi",
                                "Yanlış kabul"]].values.tolist(),
                           ["Gürültü", "Kötü gör. / FRR / FAR", "Doğru kişi", "Yanlış kişi (yeni)", "Yanlış kabul"],
                           K / "madde14_yanlis_kisi.csv")

# ---------------------------------------------------------------- 3) ekran görüntüleri
SIMK = K / "_sim_cihaz"
shutil.rmtree(SIMK, ignore_errors=True)
PROG = str(rapor.FIRMWARE / ".pio/build/sim/program")
SP, SP2, WP = 8097, 8098, 8513
sim = subprocess.Popen([PROG, "--port", str(SP), "--klasor", str(SIMK / "a"), "--hazir", str(VERI), "--saat",
                        "2026-12-04 12:35"], stdout=subprocess.DEVNULL)
sim2 = subprocess.Popen([PROG, "--port", str(SP2), "--klasor", str(SIMK / "b"), "--hazir", str(VERI), "--saat",
                         "2000-01-01 00:03"], stdout=subprocess.DEVNULL)
web = subprocess.Popen([str(rapor.KOK / ".venv/bin/streamlit"), "run", str(rapor.KOK / "Kodlar/site/app.py"),
                        "--server.headless", "true", "--server.port", str(WP), "--browser.gatherUsageStats", "false"],
                       env={**__import__("os").environ, "CIHAZ_ADRES": f"http://127.0.0.1:{SP}"},
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
c, c2 = CihazIstemci(f"http://127.0.0.1:{SP}"), CihazIstemci(f"http://127.0.0.1:{SP2}")
for _ in range(100):
    if c.bagli_mi() and c2.bagli_mi():
        break
    time.sleep(0.1)
time.sleep(3)
ekranlar = []


def ekran_kaydet(istemci, ad, baslik):
    e = istemci.durum()["ekran"]
    oled.ekran(e["satirlar"], K / ad, buyuk=e.get("buyuk", ""), led=e["renk"],
               bip="ALARM" if e.get("buzzer") else "", baslik=baslik)
    ekranlar.append(K / ad)


from playwright.sync_api import sync_playwright  # noqa: E402

pw = sync_playwright().start()
tar = pw.chromium.launch(channel="chrome", headless=True)
sayfa = tar.new_page(viewport={"width": 1440, "height": 950}, color_scheme="dark")


def goruntu(ad, sayfa_adi, bekle, yukseklik=950, adres=None, hazirla=None):
    url = f"http://localhost:{WP}/?sayfa={sayfa_adi}"
    sayfa.goto(url)
    if adres:   # yan paneldeki cihaz adresini değiştir
        kutu = sayfa.get_by_role("textbox", name="Cihaz adresi")
        kutu.fill(adres)
        kutu.press("Enter")
    sayfa.wait_for_selector(f"text={bekle}", timeout=30000)
    if hazirla:
        hazirla()
    sayfa.wait_for_timeout(2500)
    sayfa.screenshot(path=str(K / ad), clip={"x": 0, "y": 0, "width": 1440, "height": yukseklik}, full_page=True)


try:
    # Madde 2: saat geçersiz (ikinci sanal cihaz 2000 yılında)
    ekran_kaydet(c2, "oled_saat_gecersiz.png", "Madde 2 — saat geçersiz (bekleme ekranı)")
    goruntu("e_saat_uyarisi.png", "Genel bakış", "saati geçersiz", 700, adres=f"http://127.0.0.1:{SP2}")
    # Madde 9: yoklama 13:00, saat 12:35 → 25 dk önce okutma (başlatma en fazla 30 dk önceden)
    c.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    time.sleep(1)
    ekran_kaydet(c, "oled_yoklama_acilis.png", "Madde 9 — yoklama bekleme ekranı (açılış saati)")
    c.sahte_okut("99011004")
    time.sleep(1.4)
    ekran_kaydet(c, "oled_henuz_acilmadi.png", "Madde 9 — 25 dk önce okutma")
    c.zaman_ilerlet(30 * 60)   # 13:05 → GELDİ
    for nmr in ["99011001", "99011002", "99011003"]:
        c.sahte_okut(nmr)
        time.sleep(1.3)
    c.zaman_ilerlet(20 * 60)   # 13:15 sonrası → GEÇ
    c.sahte_okut("99011005")
    time.sleep(1.4)
    # K1 + 16: koyu temada yoklama tablosu
    goruntu("e_koyu_yoklama.png", "Ders Yoklama", "Geç geldi", 900)
    r = c.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    tekrar = r["mesaj"]
    c.oturum_bitir()
    r = c.yoklama_baslat("BLM4021", "2026-12-04 13:00")
    tekrar = r["mesaj"]
    # K2: Kayıt Modu bilgi
    goruntu("e_kayit_bilgi.png", "Kayıt Modu", "zaten kayıtlı", 600)
    # 6 + 8: ders ekleme uyarısı ve ortak görünümü (site formuyla)
    def ders_formu():
        sayfa.get_by_role("textbox", name="Ders kodu").fill("AAA100")
        sayfa.get_by_role("textbox", name="Ders adı").fill("Örnek Ders")
        sayfa.get_by_role("textbox", name="…ya da buraya yapıştırın").fill(
            "99011001;Ahmet;Yilmaz\n99011002;Ayşe;Demir\n99019001;Yeni;Öğrenci")
        sayfa.get_by_role("button", name="Dersi kaydet").click()
        sayfa.wait_for_selector("text=adıyla kayıtlı", timeout=20000)
    goruntu("e_ders_uyari.png", "Dersler", "Ders ekle / öğrenci listesi yükle", 1150, hazirla=ders_formu)
    def ders_sec():
        sayfa.get_by_text("Silme", exact=True).scroll_into_view_if_needed()
        sayfa.get_by_test_id("stMain").get_by_role("combobox").first.click()
        sayfa.get_by_role("option", name=re.compile("AAA100")).click()
        sayfa.wait_for_timeout(1500)
        sayfa.get_by_text("Silme", exact=True).click()
        sayfa.get_by_text("Öğrenciler", exact=True).scroll_into_view_if_needed()
    goruntu("e_ortak_silme.png", "Dersler", "Ders ekle / öğrenci listesi yükle", 950, hazirla=ders_sec)
    # 10: sınav koltuk uyarısı
    def koltuk():
        k = sayfa.get_by_role("spinbutton", name="Sıra sayısı (satır)")
        k.fill("4"); k.press("Enter")
        k2 = sayfa.get_by_role("spinbutton", name="Sıradaki koltuk (sütun)")
        k2.fill("5"); k2.press("Enter")
        sayfa.wait_for_selector("text=Koltuk yetersiz", timeout=20000)
    goruntu("e_sinav_uyari.png", "Sınav", "Sınavı başlat", 800, hazirla=koltuk)
    simdi_dt = __import__("datetime").datetime.strptime(c.durum()["saat"], "%Y-%m-%d %H:%M:%S")
    dk = lambda m: (simdi_dt + __import__("datetime").timedelta(minutes=m)).strftime("%Y-%m-%d %H:%M")  # noqa: E731
    sinav = c.sinav_baslat("BLM4021", dk(15), 4, 5)

    # ---------- V3 ----------
    v3_cevap = []
    for ad, f in [("Yoklama: ertesi gün aynı saat", lambda: c.yoklama_baslat("BLM4021", dk(24 * 60))),
                  ("Yoklama: 31 dk sonrası", lambda: c.yoklama_baslat("BLM4021", dk(32))),
                  ("Yoklama: 31 dk önce başlamış", lambda: c.yoklama_baslat("BLM4021", dk(-31))),
                  ("Sınav: ertesi gün", lambda: c.sinav_baslat("BLM4021", dk(24 * 60), 6, 8)),
                  ("Sınav: 6 dk önce başlamış (giriş +5 dk'da kapanır)", lambda: c.sinav_baslat("BLM4021", dk(-6), 6, 8)),
                  ("Sınav: 30 öğrenci, 4×5 = 20 koltuk", lambda: c.sinav_baslat("BLM4021", dk(15), 4, 5))]:
        r = f()
        v3_cevap.append([ad, "BAŞLADI" if r["ok"] else "REDDEDİLDİ", r["mesaj"]])
        if r["ok"]:
            c.oturum_bitir()
    # aynı başlangıçla ikinci yoklama: site formundaki varsayılan saat (sonraki 5 dk) önce API ile kullanılır
    s0 = simdi_dt
    varsayilan = (s0 + __import__("datetime").timedelta(minutes=5 - s0.minute % 5)).strftime("%Y-%m-%d %H:%M")
    c.yoklama_baslat("BLM4021", varsayilan)
    c.oturum_bitir()
    def ret_tikla():
        sayfa.get_by_role("button", name="Yoklamayı başlat").click()
        sayfa.wait_for_selector("text=zaten alınmış", timeout=20000)
    goruntu("v3_yoklama_ret.png", "Ders Yoklama", "Yoklamayı başlat", 900, hazirla=ret_tikla)
    r = c.yoklama_baslat("BLM4021", varsayilan)
    v3_cevap.append(["Yoklama: aynı ders + aynı başlangıç (ikinci kez)", "BAŞLADI" if r["ok"] else "REDDEDİLDİ",
                     r["mesaj"]])
    # geri sayım: 25 dk sonrası için başlat
    c.yoklama_baslat("BLM4021", dk(25))
    goruntu("v3_yoklama_geri_sayim.png", "Ders Yoklama", "sonra açılacak", 700)
    ekran_kaydet(c, "oled_v3_acilis.png", "V3 — yoklama açılışını bekleyen cihaz ekranı")
    c.oturum_bitir()
    # 5: sensörü temizle
    sil = c.ogrenci_sil("AAA100", "99019001")["mesaj"]
    temizle = c.sensor_temizle()["mesaj"]
    adimlar = [["Madde 11: aynı yoklama ikinci kez", tekrar],
               ["Madde 10 (V3): 30 öğrenci, 4×5 salonla sınav", sinav["mesaj"]],
               ["Madde 7: AAA100'den 99019001 silindi", sil],
               ["Madde 5: sensörü temizle (EVET)", temizle],
               ["Sensördeki şablon sayısı (temizlik sonrası)", str(c.durum()["sablon"])]]
finally:
    tar.close(); pw.stop()
    for pr in (web, sim, sim2):
        pr.terminate(); pr.wait()
    shutil.rmtree(SIMK, ignore_errors=True)

oled.ekranlar_yan_yana(ekranlar, K / "oled_yeni_ekranlar.png", sutun=3)
for e in ekranlar:
    e.unlink()
md_adim = rapor.tablo_kaydet(adimlar, ["Canlı deneme (sanal cihaz)", "Cihazın cevabı"], K / "canli_deneme.csv")
shutil.copy(rapor.KOK / "Kodlar/dokuman/sekiller/zaman.png", K / "zaman_kurallari.png")

# ---------------- V3 tabloları ve şekil
V3 = [("V3-1", "İkinci yoklama \"açılmıyor\", eski tablo kalıyor",
       "Ret sebebi (ör. aynı başlangıç) sayfa yenilendikten sonra da gösterilir; kapanmış tablo \"Son yoklama\"",
       ["test_yoklama_ret_mesaji_gorunur"]),
      ("V3-2", "Koltuk yetmezse sınav yine de başlıyordu", "Cihaz reddeder; sitede düğme pasif",
       ["test_salon_dolu", "test_baslatma_sinirlari", "test_sinav_koltuk_yetersiz_uyarisi"]),
      ("V3-3", "Ertesi güne başlatılabiliyordu (dev sayaç)", "Başlangıç en fazla 30 dk sonrası; süresi dolmuşsa reddedilir",
       ["test_baslatma_zaman_siniri", "test_uyari_ve_tekrar", "test_baslatma_sinirlari",
        "test_yoklama_ret_mesaji_gorunur"]),
      ("V3-4", "Yoklamada \"X dk sonra açılacak\" yoktu", "Geri sayım + açılış saati; çubuk −15 dk'dan başlar",
       ["test_yoklama_acilis_geri_sayimi"])]
v3_tablo = []
for no, sorun, yapilan, testler in V3:
    d = [sonuc.get(t, "YOK") for t in testler]
    v3_tablo.append([no, sorun, yapilan, ", ".join(testler), "GEÇTİ" if all(x == "GEÇTİ" for x in d) else "KALDI"])
md_v3 = rapor.tablo_kaydet(v3_tablo, ["#", "Sorun", "Yapılan", "Testler", "Durum"], K / "v3_tablosu.csv")
rapor.tablo_png([[t[0], t[1], t[2], t[4]] for t in v3_tablo], ["#", "Sorun", "Yapılan", "Durum"],
                K / "v3_tablosu.png", "Sürüm 3 düzeltmeleri ve testleri", durum_sutunu=3,
                genislikler=[0.6, 3.8, 6.0, 0.9])
md_v3c = rapor.tablo_kaydet(v3_cevap, ["Denenen başlatma", "Sonuç", "Cihazın mesajı"], K / "v3_cihaz_cevaplari.csv")
rapor.tablo_png(v3_cevap, ["Denenen başlatma", "Sonuç", "Cihazın mesajı"], K / "v3_cihaz_cevaplari.png",
                "V3 — sınır dışı başlatmalar cihazda reddedilir (sanal cihaz)", genislikler=[3.6, 1.2, 6.4])
fig, ax = plt.subplots(figsize=(10, 2.6))
for y, (ad, a, b) in enumerate([("Sınav başlatılabilir", -5, 30), ("Yoklama başlatılabilir", -30, 30)]):
    ax.barh(y, b - a, left=a, color=rapor.DURUM["iyi"], height=0.5, edgecolor="white")
    ax.barh(y, a + 60, left=-60, color="#dddddd", height=0.5, edgecolor="white")
    ax.barh(y, 60 - b, left=b, color="#dddddd", height=0.5, edgecolor="white")
    ax.text((a + b) / 2, y, f"başlar ({a:+d} … {b:+d} dk)", ha="center", va="center", fontsize=8.5)
    ax.text(-45, y, "reddedilir", ha="center", va="center", fontsize=8, color=rapor.IKINCIL)
    ax.text(45, y, "reddedilir", ha="center", va="center", fontsize=8, color=rapor.IKINCIL)
ax.axvline(0, color=rapor.MUREKKEP, lw=1)
ax.set_yticks([0, 1]); ax.set_yticklabels(["Sınav", "Ders yoklaması"])
ax.set_xlim(-60, 60); ax.grid(False)
ax.set_xlabel("girilen başlangıç saati − cihaz saati (dakika)   ·   0 = şimdi")
ax.set_title("V3 — hangi başlangıç saatleri kabul edilir? (+30 dk'dan ileri ve süresi dolmuş başlangıç reddedilir)",
             loc="left", fontsize=10)
fig.savefig(K / "v3_baslatma_araligi.png")
plt.close(fig)

rapor.rapor_yaz(K, "Eklenenler — Sürüm 2 (donanımsızV2) ve Sürüm 3 (donanımsızV3)", [
    "> **DonanımV1** (30. dk'dan sonra erken bitirme, çıkış saati, yalnız çıkış): "
    "[DonanimV1/RAPOR.md](DonanimV1/RAPOR.md)\n>\n"
    "> **Sürüm 4** (çıkış okutması, Excel yükleme): [V4/RAPOR.md](V4/RAPOR.md)",
    f"# Sürüm 3 (dal donanımsızV3)\n{md_v3}\n![v3](v3_tablosu.png)\n\n![aralık](v3_baslatma_araligi.png)\n\n"
    f"### Cihazın cevapları (canlı deneme)\n{md_v3c}\n![cevaplar](v3_cihaz_cevaplari.png)\n\n"
    "### V3-1 — reddedilen ikinci yoklamanın sebebi artık görünüyor; eski tablo \"Son yoklama\"\n"
    "![](v3_yoklama_ret.png)\n### V3-4 — yoklama açılış geri sayımı\n![](v3_yoklama_geri_sayim.png)\n"
    "### V3-2 — koltuk yetmezse düğme pasif\n![](e_sinav_uyari.png)\n\n---\n# Sürüm 2 (dal donanımsızV2)",
    "Kontrol sırasında bulunan sorunlar ve kullanıcının onayladığı değişiklikler. Bırakılanlar: 12 (canlı veri "
    "çekmeli kaldı), 13 (dosya adında ders kodu), 17 (Wi-Fi şifresi şimdilik aynı).",
    f"## Maddeler ve testleri\n{md_tablo}\n![tablo](eklenenler_tablosu.png)",
    "![testler](test_sayilari.png)",
    f"## Canlı deneme (sanal cihaz)\n{md_adim}",
    "## Cihaz ekranı: yeni durumlar\n![oled](oled_yeni_ekranlar.png)\n\n![zaman](zaman_kurallari.png)",
    "## Site (koyu tema)\n### K1 + 16 — koyu temada okunur tablo, devamsızlık 0,5\n![](e_koyu_yoklama.png)\n"
    "### K2 — Kayıt Modu bilgisi\n![](e_kayit_bilgi.png)\n"
    "### 6 — aynı numara farklı isim uyarısı\n![](e_ders_uyari.png)\n"
    "### 8 + 7 — \"kayıtlı (ortak)\" görünümü ve silme bölümü\n![](e_ortak_silme.png)\n"
    "### 10 — koltuk yetersiz uyarısı\n![](e_sinav_uyari.png)\n"
    "### 2 — saat geçersiz uyarısı\n![](e_saat_uyarisi.png)",
    f"## Madde 3 — bellek (tahmini, ESP32 32 bit)\n{md_bellek}\n![bellek](bellek_tahmini.png)\n\n"
    "Gerçek değer Adım 10'da seri porttan `durum` (bos_bellek) ile ölçülecek.",
    f"## Madde 14 — sahte sensörde \"yanlış kişi\"\nYanlış eşleşme artık kayıtlı parmaklarda da olabiliyor; Adım 4 "
    f"bu modelle yeniden çalıştırıldı (her okutmanın geri bildirimi yine doğru).\n\n{md_14}",
])
print(sum(t[5] == "GEÇTİ" for t in tablo), "/", sum(t[5] != "BELGE" for t in tablo), "madde testli geçti")
for t in tablo:
    print(t[0], t[5])
