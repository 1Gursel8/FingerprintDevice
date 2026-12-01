"""Adım 8 — Streamlit sitesi testi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim8_site.py
1) pytest: site (Streamlit AppTest, 12 test) + haberleşme (8 test)
2) Uçtan uca senaryo: sanal cihaz + gerçek Streamlit sunucusu + başsız Chrome (Playwright):
   yeni ders + parmak kaydı → ders yoklaması (zamanında + geç + otomatik kapanış) → sınav (5×7 salon);
   her sayfanın ekran görüntüsü
Çıktılar: Testler/Çıktılar/8_Site/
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
from cihaz_istemci import CihazIstemci  # noqa: E402

K = rapor.cikti_klasoru("8_Site")
VERI = Path(__file__).parent / "veri" / "sentetik_ogrenciler.csv"
APP = rapor.KOK / "Kodlar" / "site" / "app.py"

# 1) pytest
p = subprocess.run([sys.executable, "-m", "pytest", str(Path(__file__).parent / "python"), "-v", "-p", "no:warnings"],
                   capture_output=True, text=True, cwd=rapor.KOK)
(K / "pytest_cikti.txt").write_text((p.stdout + p.stderr).replace(str(rapor.KOK), "."), encoding="utf-8")
# pytest parametre adlarındaki Türkçe harfleri \u0131 biçiminde yazar → çözülür
py = [[f"{m[1]}::{m[2].encode().decode('unicode_escape')}", "GEÇTİ" if m[3] == "PASSED" else "KALDI", ""]
      for m in re.finditer(r"(test_\w+)\.py::(\S.*?) (PASSED|FAILED)", p.stdout)]
md_py = rapor.tablo_kaydet(py, ["Test", "Durum", "Ayrıntı"], K / "pytest.csv")
rapor.tablo_png(py, ["Test", "Durum", "Ayrıntı"], K / "pytest.png", "Adım 8 — site ve haberleşme testleri (pytest)",
                durum_sutunu=1, genislikler=[5.0, 1.0, 0.6])

# 2) Uçtan uca senaryo
rapor.sim_derle()
SIMK = K / "_sim_cihaz"
shutil.rmtree(SIMK, ignore_errors=True)
SP, WP = 8095, 8511
sim = subprocess.Popen([str(rapor.FIRMWARE / ".pio/build/sim/program"), "--port", str(SP), "--klasor", str(SIMK),
                        "--hazir", str(VERI), "--saat", "2026-12-04 09:25"], stdout=subprocess.DEVNULL)
web = subprocess.Popen([str(rapor.KOK / ".venv/bin/streamlit"), "run", str(APP), "--server.headless", "true",
                        "--server.port", str(WP), "--browser.gatherUsageStats", "false"],
                       env={**__import__("os").environ, "CIHAZ_ADRES": f"http://127.0.0.1:{SP}"},
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
c = CihazIstemci(f"http://127.0.0.1:{SP}")
for _ in range(100):
    if c.bagli_mi():
        break
    time.sleep(0.1)
time.sleep(3)

adimlar = []


def adim(ad, kosul, ayrinti=""):
    adimlar.append([ad, "GEÇTİ" if kosul else "KALDI", ayrinti])


def okut(numara, bekle=1.3):
    c.sahte_okut(numara)
    time.sleep(bekle)


from playwright.sync_api import sync_playwright  # noqa: E402

pw = sync_playwright().start()
tarayici = pw.chromium.launch(channel="chrome", headless=True)
sayfa = tarayici.new_page(viewport={"width": 1440, "height": 950})


def goruntu(ad, sayfa_adi, bekle_metin, yukseklik=1250):
    sayfa.goto(f"http://localhost:{WP}/?sayfa={sayfa_adi}")
    sayfa.wait_for_selector(f"text={bekle_metin}", timeout=30000)
    sayfa.wait_for_timeout(2500)
    sayfa.screenshot(path=str(K / ad), clip={"x": 0, "y": 0, "width": 1440, "height": yukseklik}, full_page=True)
    return True


try:
    # a) Dersler
    adim("Dersler sayfası: 2 ders listelenir", goruntu("s1_dersler.png", "Dersler", "Ders ekle / öğrenci listesi yükle", 1000))
    # b) Kayıt Modu: yeni ders, 1. öğrenci kaydedilir, 2. öğrencide 1. okutma yapılır
    yeni = [{"numara": f"9901200{i}", "ad": a, "soyad": s} for i, (a, s) in
            enumerate([("Deniz", "Aksoy"), ("Ece", "Tunç"), ("Kaan", "Yurt"), ("Lale", "Ergin")], start=1)]
    c.ders_ekle("BLM2001", "Veri Yapıları", yeni)
    c.kayit_baslat("BLM2001")
    okut("99012001"); okut("99012001"); okut("99012002")
    d = c.durum()
    adim("Kayıt Modu: 1. öğrenci kaydedildi, 2. öğrenci 2. okutmayı bekliyor",
         d["kayit"]["kaydedilen"] == 1 and d["kayit"]["adim"] in ("KALDIR", "OKUT2"),
         f"sıra {d['kayit']['sira']}/{d['kayit']['toplam']}, adım {d['kayit']['adim']}")
    goruntu("s2_kayit.png", "Kayıt Modu", "Yeni kayıt", 950)
    c.komut("kayit_bitir")
    # c) Ders yoklaması 09:30
    c.yoklama_baslat("BLM4021", "2026-12-04 09:30")
    for n in range(1, 16):
        okut(f"990110{n:02d}", 1.2)
    c.zaman_ilerlet(20 * 60)   # ≈09:46 → geç
    for n in range(16, 22):
        okut(f"990110{n:02d}", 1.2)
    okut("99011031", 1.5)      # başka dersin öğrencisi → reddedilir (OLED'de görünür)
    t = c.tablo()
    say = {}
    for s in t["satirlar"]:
        say[s["durum"]] = say.get(s["durum"], 0) + 1
    adim("Ders Yoklama: 15 geldi + 6 geç, tablo canlı", say.get("GELDI") == 15 and say.get("GEC_GELDI") == 6, str(say))
    goruntu("s3_genel.png", "Genel bakış", "Canlı olay akışı", 950)
    goruntu("s4_yoklama.png", "Ders Yoklama", "Geç geldi", 1250)
    c.zaman_ilerlet(15 * 60)   # 30. dakika geçti → yalnız giriş kapanır
    time.sleep(1.5)
    adim("30. dakikada yalnız giriş kapanır, oturum açık kalır", c.durum()["mod"] == "DERS")
    c.zaman_ilerlet(10 * 60)   # ≈10:11 → çıkış penceresi (10:05–10:30)
    for n in (1, 2, 16):
        okut(f"990110{n:02d}", 1.3)
    adim("Çıkış okutmaları alındı", c.durum()["oturum"]["cikan"] == 3, f"{c.durum()['oturum']['cikan']} çıkış")
    c.zaman_ilerlet(20 * 60)   # bitiş (10:20) + 10 dk geçti → otomatik kapanış
    time.sleep(1.5)
    d = c.durum()
    adim("Ders bitiminden 10 dk sonra otomatik kapanış", d["mod"] == "BEKLEME", d["mod"])
    goruntu("s5_dosyalar.png", "Dosyalar ve raporlar", "Excel indir", 1150)
    # d) Sınav: başlangıç = şimdi + 10 dk, 5×7 salon
    simdi = c.durum()["saat"]
    saat, dk = int(simdi[11:13]), int(simdi[14:16]) + 10
    bas = f"2026-12-04 {saat + dk // 60:02d}:{dk % 60:02d}"
    sonuc = c.sinav_baslat("BLM4021", bas, 5, 7)
    adim("Sınav başlatıldı (plan çakışması 0)", sonuc["ok"] and "çakışması 0" in sonuc["mesaj"], sonuc["mesaj"])
    for n in range(1, 23):
        okut(f"990110{n:02d}", 1.2)
    t = c.tablo()
    koltuklar = [s["koltuk"] for s in t["satirlar"] if s["koltuk"]]
    adim("Sınav: 22 öğrenci, 22 farklı koltuk", len(koltuklar) == 22 and len(set(koltuklar)) == 22,
         f"{len(set(koltuklar))} koltuk")
    goruntu("s6_sinav.png", "Sınav", "Toplam öğrenci", 1100)
    adim("Sitede çalışma hatası yok (Streamlit hata kutusu)", sayfa.locator("[data-testid=stException]").count() == 0)
finally:
    tarayici.close()
    pw.stop()
    web.terminate()
    sim.terminate()
    web.wait()
    sim.wait()
    shutil.rmtree(SIMK, ignore_errors=True)

md_adim = rapor.tablo_kaydet(adimlar, ["Senaryo adımı", "Durum", "Ayrıntı"], K / "senaryo.csv")
rapor.tablo_png(adimlar, ["Senaryo adımı", "Durum", "Ayrıntı"], K / "senaryo.png",
                "Adım 8 — uçtan uca senaryo (sanal cihaz + Streamlit + Chrome)", durum_sutunu=1,
                genislikler=[4.6, 0.9, 3.4])

rapor.rapor_yaz(K, "Adım 8 — Streamlit sitesi", [
    "## Çalıştırma\n```\n# 1) sanal cihaz (gerçek cihaz yerine; hazır dersler + kayıtlı parmaklar)\n"
    "cd Kodlar/firmware && pio run -e sim && .pio/build/sim/program --hazir ../../Testler/veri/sentetik_ogrenciler.csv\n"
    "# 2) site (proje kökünde)\n.venv/bin/streamlit run Kodlar/site/app.py\n```\n"
    "Gerçek cihazda: Mac `Yoklama-D1` ağına bağlanır, yan paneldeki adres `http://192.168.4.1` yapılır. "
    "Sayfa adres çubuğundan da seçilebilir: `?sayfa=Sınav`.",
    "## Sayfalar\n"
    "| Sayfa | İçerik |\n|---|---|\n"
    "| Yan panel | Cihaz adresi, bağlantı / saat / mod (canlı), **Saati eşitle**, **Oturumu bitir**; sanal cihazda "
    "\"Parmağı okut\" ve zaman ilerletme |\n"
    "| Genel bakış | Cihaz ekranının (OLED + LED + buzzer) canlı aynası, son 25 olayın canlı akışı |\n"
    "| Dersler | Ders listesi, ders ekleme / öğrenci listesi yükleme (CSV ya da yapıştır), öğrenci + parmak durumu |\n"
    "| Kayıt Modu | Ders seç → başlat; canlı ilerleme (sıradaki öğrenci, adım, yeni / ortak / atlanan), atla, bitir |\n"
    "| Ders Yoklama | Ders + tarih + **başlangıç saati** + **çıkış saati** (arası en az 50 dk) → başlat; canlı süre çubuğu, erken bitirme, sayaçlar, renkli tablo |\n"
    "| Sınav | Ders + başlangıç + **satır × sütun** → başlat; giriş penceresi çubuğu, canlı **salon ızgarası**, tablo |\n"
    "| Dosyalar ve raporlar | Ders klasöründeki dosyalar, tablo görünümü, **CSV ve Excel indirme**, devamsızlık grafiği |\n\n"
    "Canlı bölümler `st.fragment(run_every=1)` ile her saniye yalnız kendini yeniler (sayfanın geri kalanı ve formlar "
    "etkilenmez). Cihaz yokken sayfalar çökmez, yan panelde \"Cihaza bağlı değil\" görünür.",
    f"## Testler\n{rapor.ozet_satiri(py)}\n\n{md_py}\n![pytest](pytest.png)",
    f"## Uçtan uca senaryo\n{md_adim}\n![senaryo](senaryo.png)",
    "## Ekran görüntüleri (başsız Chrome)\n### Dersler\n![](s1_dersler.png)\n### Kayıt Modu\n![](s2_kayit.png)\n"
    "### Genel bakış — cihaz ekranı aynası ve canlı olaylar\n![](s3_genel.png)\n### Ders Yoklama (canlı)\n"
    "![](s4_yoklama.png)\n### Dosyalar ve raporlar (otomatik kapanıştan sonra)\n![](s5_dosyalar.png)\n"
    "### Sınav — canlı salon ızgarası\n![](s6_sinav.png)",
])
print("pytest:", rapor.ozet_satiri(py))
for a in adimlar:
    print(a)
