"""Adım 7 — ESP32 ↔ Mac haberleşme altyapısı testi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim7_haberlesme.py
1) API birim testleri (test_08_api, C++)  2) Python istemci + gerçek HTTP ile sanal cihaz testleri (pytest)
3) Ölçümler: uç başına cevap süresi ve boyutu, 2000 ardışık istek, okutma → sitede görünme süresi (1 sn sorgulama)
Çıktılar: Testler/Çıktılar/7_Haberlesme/
Not: ölçümler Mac içi (127.0.0.1); Wi-Fi üzerinden gerçek ESP32 süreleri Adım 10'da ölçülecek.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
sys.path.insert(0, str(Path(__file__).parents[1] / "Kodlar" / "site"))
import rapor  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from cihaz_istemci import CihazIstemci  # noqa: E402

K = rapor.cikti_klasoru("7_Haberlesme")
VERI = Path(__file__).parent / "veri" / "sentetik_ogrenciler.csv"

# 1) C++ API birim testleri
testler, _, ham = rapor.pio_test("test_08_api")
(K / "birim_test_cikti.txt").write_text(ham, encoding="utf-8")
md_test = rapor.tablo_kaydet(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.csv")
rapor.tablo_png(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.png",
                "Adım 7 — API birim testleri (C++)", durum_sutunu=1, genislikler=[3.2, 1.0, 1.6])

# 2) pytest
p = subprocess.run([sys.executable, "-m", "pytest", str(Path(__file__).parent / "python"), "-v"],
                   capture_output=True, text=True, cwd=rapor.KOK)
(K / "pytest_cikti.txt").write_text((p.stdout + p.stderr).replace(str(rapor.KOK), "."), encoding="utf-8")
py = [[m[1], "GEÇTİ" if m[2] == "PASSED" else "KALDI", ""]
      for m in re.finditer(r"::(\w+) (PASSED|FAILED)", p.stdout) for m in [(None, m[1], m[2])]]
md_py = rapor.tablo_kaydet(py, ["Test", "Durum", "Ayrıntı"], K / "pytest.csv")
rapor.tablo_png(py, ["Test", "Durum", "Ayrıntı"], K / "pytest.png", "Adım 7 — Python istemci ↔ sanal cihaz (HTTP) testleri",
                durum_sutunu=1, genislikler=[3.6, 1.0, 1.0])

# 3) Ölçümler
rapor.sim_derle()
port = 8093
sim = subprocess.Popen([str(rapor.FIRMWARE / ".pio/build/sim/program"), "--port", str(port), "--klasor",
                        str(K / "_sim_cihaz"), "--hazir", str(VERI), "--saat", "2026-12-04 12:58"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
c = CihazIstemci(f"http://127.0.0.1:{port}")
for _ in range(100):
    if c.bagli_mi():
        break
    time.sleep(0.05)
c.yoklama_baslat("BLM4021", "2026-12-04 13:00")
for n in range(1, 11):
    c.sahte_okut(numara=f"990110{n:02d}")
    time.sleep(1.3)


def olc(ad, f, n=200):
    sureler, boyut = [], 0
    for _ in range(n):
        t = time.perf_counter()
        r = f()
        sureler.append((time.perf_counter() - t) * 1000)
        boyut = len(str(r).encode())
    a = np.array(sureler)
    return [ad, n, f"{a.mean():.2f}", f"{np.percentile(a, 95):.2f}", f"{a.max():.1f}", f"{boyut / 1024:.1f}"], a


olcumler, dagilim = [], {}
for ad, f in [("GET /api/durum", c.durum), ("GET /api/olaylar?sonra=0", lambda: c.olaylar(0)),
              ("GET /api/dersler", c.dersler), ("GET /api/ogrenciler?ders=BLM4021", lambda: c.ogrenciler("BLM4021")),
              ("GET /api/tablo", c.tablo), ("GET /api/dosya (yoklama CSV)", lambda: c.dosya(c.tablo()["dosya"])),
              ("POST /api/komut (hatalı komut)", lambda: c.komut("yok"))]:
    s, a = olc(ad, f)
    olcumler.append(s)
    dagilim[ad] = a
bas = ["Uç", "İstek", "Ort. ms", "p95 ms", "En çok ms", "Cevap KB"]
md_olc = rapor.tablo_kaydet(olcumler, bas, K / "uc_olcumleri.csv")
rapor.tablo_png(olcumler, bas, K / "uc_olcumleri.png", "Uç başına cevap süresi (Mac içi, sanal cihaz)",
                genislikler=[3.2, 0.7, 0.8, 0.8, 1.0, 0.9])

# dayanıklılık: 2000 ardışık durum isteği
hata = 0
t0 = time.perf_counter()
for i in range(2000):
    try:
        if c.durum() is None:
            hata += 1
    except Exception:
        hata += 1
gecen = time.perf_counter() - t0

# okutma → sitede görünme (site her 1 sn'de olaylar(sonra=son) çağırır)
gorunme = []
son = c.durum()["son_olay"]
for n in range(11, 31):
    numara = f"990110{n:02d}"
    t_okut = time.perf_counter()
    c.sahte_okut(numara=numara)
    faz = np.random.default_rng(n).uniform(0, 1.0)   # sitenin sorgulama fazı rastgele
    time.sleep(faz)
    while True:
        yeni = [o for o in c.olaylar(son) if o["numara"] == numara]
        if yeni:
            gorunme.append((time.perf_counter() - t_okut) * 1000)
            son = max(o["no"] for o in c.olaylar(son))
            break
        time.sleep(1.0)
    time.sleep(1.0)
sim.terminate()
sim.wait()
import shutil  # noqa: E402
shutil.rmtree(K / "_sim_cihaz", ignore_errors=True)
g = np.array(gorunme)
kararlilik = [["2000 ardışık GET /api/durum", f"{hata} hata", f"{2000 / gecen:.0f} istek/sn",
               "GEÇTİ" if hata == 0 else "KALDI"],
              ["Okutma → sitede görünme (1 sn sorgulama, 20 ölçüm)", f"ort {g.mean():.0f} ms",
               f"en çok {g.max():.0f} ms", "GEÇTİ" if g.max() <= 3000 else "KALDI"]]
md_kar = rapor.tablo_kaydet(kararlilik, ["Ölçüt", "Sonuç", "Ayrıntı", "Durum (hedef ≤ 3 sn)"], K / "kararlilik.csv")

fig, ax = plt.subplots(figsize=(8, 3.4))
ax.hist(g, bins=np.arange(0, 2600, 150), color=rapor.KATEGORIK[0], edgecolor="white", linewidth=2)
ax.axvline(3000, color=rapor.DURUM["kritik"], ls="--", lw=1.4)
ax.text(2950, ax.get_ylim()[1] * 0.9, "hedef ≤ 3 sn", ha="right", fontsize=8, color=rapor.IKINCIL)
ax.set_xlim(0, 3200)
ax.set_xlabel("parmak okutma isteğinden olayın sitede görünmesine (ms)")
ax.set_ylabel("ölçüm")
ax.set_title("Canlı akış gecikmesi = parmak koyma (0,3 sn) + okuma/arama (~0,5 sn) + sorgulama aralığı (≤1 sn)",
             loc="left", fontsize=9)
fig.savefig(K / "canli_akis_gecikmesi.png")
plt.close(fig)

# Mimari şema
fig, ax = plt.subplots(figsize=(11, 4.3))
ax.axis("off"); ax.set_xlim(0, 11); ax.set_ylim(0, 4.3)


def kutu(x, y, w, h, metin, renk, yazi="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=renk, ec="white", lw=2))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", fontsize=8.5, color=yazi, weight="bold")


kutu(0.2, 2.3, 3.4, 1.7, "ESP32\nWi-Fi AP 'Yoklama-D1'\nWebServer :80 (loop içinde)\n→ apiIsle() → Cihaz", rapor.KATEGORIK[2])
kutu(0.2, 0.3, 3.4, 1.5, "Mac'te SANAL cihaz\n127.0.0.1:8080\naynı apiIsle() + Cihaz\n+ sahte_okut, zaman_ilerlet",
     rapor.KATEGORIK[6])
kutu(7.4, 1.3, 3.4, 1.8, "Mac: Streamlit sitesi (Adım 8)\ncihaz_istemci.py\nher 1 sn: /api/durum,\n/api/olaylar?sonra=N",
     rapor.KATEGORIK[0])
for y in (3.15, 1.05):
    ax.annotate("", xy=(3.65, y), xytext=(7.35, 2.2), arrowprops=dict(arrowstyle="<->", color=rapor.IKINCIL, lw=1.6))
ax.text(5.5, 3.2, "Wi-Fi, HTTP + JSON\nhttp://192.168.4.1", ha="center", fontsize=8.5, color=rapor.MUREKKEP)
ax.text(5.5, 0.85, "aynı API, yerel ağ yok\n(geliştirme ve test)", ha="center", fontsize=8.5, color=rapor.MUREKKEP)
ax.set_title("Haberleşme mimarisi: site hangi cihaza bağlandığını bilmez — yalnız adres değişir", loc="left")
fig.savefig(K / "mimari.png")
plt.close(fig)

uclar = [["GET", "/api/durum", "saat, mod, sensör, ekran (OLED aynası), kayıt ilerlemesi, açık oturum sayaçları"],
         ["GET", "/api/olaylar?sonra=N", "N'den sonraki en çok 100 olay — canlı akış"],
         ["GET", "/api/dersler", "dersler + öğrenci / kayıtlı parmak sayısı"],
         ["GET", "/api/ogrenciler?ders=KOD", "dersin öğrencileri ve şablon numaraları"],
         ["GET", "/api/tablo", "açık ya da son yoklama / sınav tablosu (sınavda salon ve koltuklar)"],
         ["GET", "/api/dosyalar?ders=KOD", "ders klasöründeki dosyalar"],
         ["GET", "/api/dosya?yol=/KOD/x.csv", "dosyanın kendisi (CSV) — Excel/CSV indirme için"],
         ["POST", "/api/komut", "ders_ekle, kayit_baslat/atla/bitir, yoklama_baslat (sure_dk), ders_erken_bitir, sinav_baslat, oturum_bitir, saat_ayarla"],
         ["POST", "/api/komut (yalnız sanal)", "sahte_okut, zaman_ilerlet, hiz, sim_bilgi"]]
md_uclar = rapor.tablo_kaydet(uclar, ["Yöntem", "Uç", "İçerik"], K / "api_uclari.csv")

rapor.rapor_yaz(K, "Adım 7 — ESP32 ↔ Mac haberleşme altyapısı", [
    "## Ne yapıldı\n"
    "- `lib/cekirdek/api.{h,cpp}`: HTTP JSON API (saf C++). Gelen istek → `Cihaz` durumu / komutu → JSON.\n"
    "- `src/donanim/web.{h,cpp}`: ESP32 kendi Wi-Fi ağını açar (`Yoklama-D1`, WPA2, `192.168.4.1`), Arduino `WebServer` "
    "`loop()` içinde `handleClient()` ile çalışır (tek iş parçacığı: kilit gerekmez). Seri porttan da `GET /api/...` "
    "yazılabilir (donanım testleri için).\n"
    "- `src/sim/sim_main.cpp`: Mac'te **sanal ESP32**: aynı çekirdek + aynı API + küçük HTTP sunucusu; sahte okutma, "
    "zaman ilerletme ve hız komutları.\n"
    "- `Kodlar/site/cihaz_istemci.py`: Python istemcisi (Streamlit kullanacak). Canlı akış: son olay numarasını saklayıp "
    "yalnız yeni olayları çeker.\n"
    "- Bulunan ve düzeltilen: sanal cihazda art arda iki sahte okutmada parmak \"kalkmadan\" değişiyordu; artık önce "
    "kaldırılıyor (gerçek sensör davranışı). `pio test` diğer ortamların derlemesini sildiği için pytest oturum başında "
    "sanal cihazı derliyor.",
    "![mimari](mimari.png)",
    f"## API uçları\n{md_uclar}",
    f"## Birim testleri (C++)\n{rapor.ozet_satiri(testler)}\n\n{md_test}\n![birim](birim_testleri.png)",
    f"## Python ↔ sanal cihaz (gerçek HTTP)\n{rapor.ozet_satiri(py)}\n\n{md_py}\n![pytest](pytest.png)",
    f"## Ölçümler\n{md_olc}\n![uçlar](uc_olcumleri.png)\n\n{md_kar}\n\n![canlı](canli_akis_gecikmesi.png)\n\n"
    "**Not:** Bu süreler Mac içidir (127.0.0.1). ESP32 + Wi-Fi'de cevaplar daha yavaş olacaktır (tipik 20–100 ms); "
    "hedef \"okutmadan sonra sitede ≤ 3 sn\" için 1 sn sorgulama yeterli pay bırakır. Adım 10'da gerçek cihazla ölçülecek.",
])
print("Birim:", rapor.ozet_satiri(testler), "| pytest:", rapor.ozet_satiri(py))
for s in olcumler + kararlilik:
    print(s)
