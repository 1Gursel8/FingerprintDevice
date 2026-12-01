"""Adım 5 — Ders Yoklama Modu testi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim5_ders_yoklama.py
1) Birim testleri (test_05_yoklama)
2) Sanal cihazda 5 haftalık BLM4021 yoklaması (30 öğrenci, rastgele geliş saatleri, tekrar okutma, başka ders,
   kayıtsız parmak); her kararın ve dosyanın Python'da bağımsız olarak hesaplanan beklenenle karşılaştırılması
Çıktılar: Testler/Çıktılar/5_DersYoklama/
"""
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
import rapor  # noqa: E402
import oled  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

K = rapor.cikti_klasoru("5_DersYoklama")
VERI = Path(__file__).parent / "veri" / "sentetik_ogrenciler.csv"
N_OTURUM = 5

# 1) Birim testleri
testler, _, ham = rapor.pio_test("test_05_yoklama")
(K / "birim_test_cikti.txt").write_text(ham, encoding="utf-8")
md_test = rapor.tablo_kaydet(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.csv")
rapor.tablo_png(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.png",
                "Adım 5 — Ders Yoklama birim testleri", durum_sutunu=1, genislikler=[3.2, 1.0, 1.6])

# 2) Simülasyon
rapor.sim_derle()
SIM = K / "simulasyon"
if SIM.exists():
    shutil.rmtree(SIM)
subprocess.run([str(rapor.FIRMWARE / ".pio/build/sim/program"), "deney", "yoklama", str(VERI), str(SIM),
                str(N_OTURUM), "42"], check=True, capture_output=True)
oku = lambda p: pd.read_csv(p, sep=";", dtype=str, keep_default_na=False)  # noqa: E731
plan, olay, canli = oku(SIM / "plan.csv"), oku(SIM / "olaylar.csv"), pd.read_csv(SIM / "canli.csv", sep=";")
for df in (plan, olay):
    df["oturum"] = df.oturum.astype(int)
olay["gecen_sn"] = olay.gecen_sn.astype(int)
plan["plan_sn"] = pd.to_numeric(plan.plan_sn, errors="coerce")   # gelmeyenlerde boş → NaN
ogr = oku(VERI)
ders = set(ogr[ogr.dersler.str.contains("BLM4021")].numara)
dosyalar = sorted((SIM / "cihaz" / "BLM4021").glob("yoklama_*.csv"))


def kural(sn):
    """Bağımsız (Python) kural: KARARLAR R4"""
    return "GELDI" if sn < 15 * 60 else ("GEC_GELDI" if sn < 30 * 60 else "KAPALI")


kontroller = []


def kontrol(ad, kosul, ayrinti=""):
    kontroller.append([ad, "GEÇTİ" if kosul else "KALDI", ayrinti])


yk = olay[olay.tur == "YOKLAMA"]
ilk = yk[yk.durum.isin(["GELDI", "GEC_GELDI"])]
kontrol("K1 Her GELDİ/GEÇ kararı kurala uyuyor (okutma saniyesine göre)",
        all(kural(r.gecen_sn) == r.durum for r in ilk.itertuples()), f"{len(ilk)} karar")
kapanis = olay[olay.durum == "YOKLAMA_KAPANDI"]
giris_k = olay[olay.durum == "GIRIS_KAPANDI"]
yc_plan = plan[(plan.tur == "cok_gec") & (plan.plan_sn >= 35 * 60)]   # girişi yok, çıkış penceresinde okuttu
yc = yk[yk.durum == "YALNIZ_CIKIS"]
kapali_plan = (plan.tur == "cok_gec").sum() - len(yc_plan)
kontrol("K2 30. dakikada giriş, 60. dakikada (bitiş 50 + 10) oturum kapanır; 30'dan sonra giriş yok",
        (ilk.gecen_sn < 30 * 60).all() and len(giris_k) == len(kapanis) == N_OTURUM
        and giris_k.gecen_sn.between(1800, 1802).all() and kapanis.gecen_sn.between(3600, 3602).all()
        and (yk.durum == "KAPALI").sum() == kapali_plan,
        f"{(yk.durum == 'KAPALI').sum()} geç deneme reddedildi")
kontrol("K3 İkinci okutma → ZATEN_VAR (yeni kayıt yok)",
        (yk[yk.durum == "ZATEN_VAR"].groupby(["oturum", "numara"]).size() >= 1).all()
        and len(yk[yk.durum == "ZATEN_VAR"]) == plan.tur.isin(["tekrar", "cikis_erken"]).sum(),
        f"{(plan.tur == 'tekrar').sum()} tekrar + {(plan.tur == 'cikis_erken').sum()} erken çıkış denemesi")
kontrol("K4 Başka dersin öğrencisi → DERSTE_YOK", (yk.durum == "DERSTE_YOK").sum() == (plan.tur == "baska_ders").sum(),
        f"{(yk.durum == 'DERSTE_YOK').sum()} okutma")
kontrol("K5 Kayıtsız parmak → TANINMADI", (yk.durum == "TANINMADI").sum() == (plan.tur == "kayitsiz").sum(),
        f"{(yk.durum == 'TANINMADI').sum()} okutma")

cik = yk[yk.durum == "CIKIS_ALINDI"]
kontrol("K9 Çıkışlar yalnız bitiş −15 … +10 dk içinde (35:00–60:00) ve planlananların hepsi alındı",
        cik.gecen_sn.between(35 * 60, 60 * 60 - 1).all()
        and set(zip(cik.oturum, cik.numara)) == set(zip(plan[plan.tur == "cikis"].oturum,
                                                         plan[plan.tur == "cikis"].numara)), f"{len(cik)} çıkış")

kontrol("K10 Girişi olmayıp çıkış penceresinde (35:00–60:00) okutan → YALNIZ_CIKIS",
        len(yc) > 0 and set(zip(yc.oturum, yc.numara)) == set(zip(yc_plan.oturum, yc_plan.numara))
        and yc.gecen_sn.between(35 * 60, 60 * 60 - 1).all(), f"{len(yc)} okutma")

# dosya karşılaştırması: beklenen durum, plandaki ilk okutma saatinden
hatali = 0
tablolar = []
for k, yol in enumerate(dosyalar, start=1):
    t = oku(yol)
    t["oturum"] = k
    tablolar.append(t)
    p = plan[(plan.oturum == k) & plan.numara.isin(ders) & plan.tur.isin(["zamaninda", "gec", "cok_gec"])]
    yalniz = set(yc_plan[yc_plan.oturum == k].numara)
    cikan = set(plan[(plan.oturum == k) & (plan.tur == "cikis")].numara) | yalniz
    ilk_okutma = {r.numara: r.plan_sn for r in p.itertuples()}
    for r in t.itertuples():
        sn = ilk_okutma.get(r.numara)
        beklenen = "GELMEDI" if sn is None or kural(sn) == "KAPALI" else kural(sn)
        if r.numara in yalniz:
            beklenen = "YALNIZ_CIKIS"
        # KARARLAR R4d, R4f: geldi 0 / 0,5 · geç 0,5 / 1 (çıkış okuttu / okutmadı) · yalnız çıkış 0,5 · gelmedi 1
        dev = {("GELDI", True): "0", ("GELDI", False): "0.5", ("GEC_GELDI", True): "0.5", ("GEC_GELDI", False): "1",
               ("YALNIZ_CIKIS", True): "0.5", ("GELMEDI", False): "1"}[(beklenen, r.numara in cikan)]
        if r.durum != beklenen or r.devamsizlik != dev or bool(r.cikis_saati) != (r.numara in cikan):
            hatali += 1
kontrol("K6 Yoklama dosyaları: her öğrencinin durumu ve devamsızlığı beklenenle aynı", hatali == 0,
        f"{N_OTURUM} dosya × {len(ders)} öğrenci, {hatali} hata")
kontrol("K7 Dosya adları ders koduyla ve başlangıç saatiyle",
        [y.name for y in dosyalar] == [f"yoklama_202612{g:02d}_1300.csv" for g in (1, 8, 15, 22, 29)],
        ", ".join(y.name for y in dosyalar[:2]) + " …")
tum = pd.concat(tablolar)
tum["dev"] = tum.devamsizlik.astype(float)
beklenen_top = tum.groupby("numara").dev.sum()
dv = oku(SIM / "cihaz" / "BLM4021" / "devamsizlik.csv").set_index("numara")
kontrol("K8 devamsizlik.csv toplamları = 5 oturumun toplamı",
        all(abs(float(dv.loc[n, "toplam_devamsizlik"]) - beklenen_top[n]) < 1e-9 for n in beklenen_top.index)
        and (dv.oturum.astype(int) == N_OTURUM).all(), f"{len(dv)} öğrenci")
md_k = rapor.tablo_kaydet(kontroller, ["Kontrol", "Durum", "Ayrıntı"], K / "kontroller.csv")
rapor.tablo_png(kontroller, ["Kontrol", "Durum", "Ayrıntı"], K / "kontroller.png",
                "Adım 5 — 5 oturumluk yoklama simülasyonu: bağımsız kontroller", durum_sutunu=1,
                genislikler=[5.0, 0.9, 2.4])

# Oturum özeti
oz = []
for k in range(1, N_OTURUM + 1):
    t = tum[tum.oturum == k]
    oz.append([k, dosyalar[k - 1].name, (t.durum == "GELDI").sum(), (t.durum == "GEC_GELDI").sum(),
               (t.durum == "GELMEDI").sum(), (t.durum == "YALNIZ_CIKIS").sum(), (t.cikis_saati != "").sum(),
               ((t.durum != "GELMEDI") & (t.cikis_saati == "")).sum(), f"{t.dev.sum():g}"])
md_oz = rapor.tablo_kaydet(oz, ["Oturum", "Dosya", "Geldi", "Geç geldi", "Gelmedi (1)", "Yalnız çıkış (0,5)", "Çıkış okutan",
                                "Çıkış okutmayan (+0,5)", "Toplam devamsızlık"],
                           K / "oturum_ozeti.csv")

# Grafik 1: oturum 1 geliş zaman çizelgesi
RENK = {"GELDI": rapor.DURUM["iyi"], "GEC_GELDI": rapor.DURUM["uyari"], "ZATEN_VAR": rapor.IKINCIL,
        "DERSTE_YOK": rapor.DURUM["ciddi"], "TANINMADI": rapor.DURUM["kritik"], "TANINDI": rapor.KATEGORIK[6],
        "CIKIS_ALINDI": rapor.KATEGORIK[0], "YALNIZ_CIKIS": "#b4590a", "KAPALI": rapor.KATEGORIK[4]}
AD = {"GELDI": "GELDİ", "GEC_GELDI": "GEÇ GELDİ", "ZATEN_VAR": "zaten var (tekrar / erken çıkış denemesi)",
      "CIKIS_ALINDI": "çıkış alındı", "YALNIZ_CIKIS": "yalnız çıkış (girişi yok)", "KAPALI": "giriş kapandıktan sonra gelen",
      "DERSTE_YOK": "derse kayıtlı değil", "TANINMADI": "eşleşme yok", "TANINDI": "yoklama kapandıktan sonra (tanıma)"}
o1 = olay[(olay.oturum == 1) & olay.tur.isin(["YOKLAMA", "TANIMA"])]
fig, ax = plt.subplots(figsize=(11, 4.2))
ax.axvspan(-10, 15, color=rapor.DURUM["iyi"], alpha=0.07)
ax.axvspan(15, 30, color=rapor.DURUM["uyari"], alpha=0.10)
ax.axvspan(30, 35, color="#999999", alpha=0.10)
ax.axvspan(35, 60, color=rapor.KATEGORIK[0], alpha=0.08)
for x, t in [(0, "başlangıç 13:00"), (15, "13:15"), (30, "13:30"), (35, "çıkış açılır 13:35"),
             (50, "bitiş 13:50"), (60, "14:00")]:
    ax.axvline(x, color=rapor.EKSEN, lw=1.2)
    ax.text(x + 0.2, 1.02, t, transform=ax.get_xaxis_transform(), fontsize=8, color=rapor.IKINCIL)
sira = {n: i for i, n in enumerate(sorted(set(o1.numara) - {""}))}
for d, g in o1.groupby("durum"):
    y = [sira.get(n, -1.5) for n in g.numara]
    ax.scatter(g.gecen_sn / 60, y, s=42, color=RENK.get(d, "k"), label=AD.get(d, d), edgecolor="white", lw=1.5,
               zorder=3)
ax.set_xlim(-10, 62)
ax.set_yticks(list(sira.values())); ax.set_yticklabels([n[-2:] for n in sira], fontsize=6)
ax.set_xlabel("başlangıçtan itibaren dakika")
ax.set_ylabel("öğrenci (son iki hane)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, fontsize=8)
ax.set_title("Oturum 1 — her okutmanın zamanı ve kararı (giriş −15…30, çıkış 35…60. dk)",
             loc="left", fontsize=10, pad=20)
fig.savefig(K / "oturum1_zaman_cizelgesi.png")
plt.close(fig)

# Grafik 2: canlı tablo sayaçları (oturum 1)
c1 = canli[canli.oturum == 1]
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.stackplot(c1.gecen_sn / 60, c1.geldi, c1.gec_geldi, c1.bekleniyor,
             colors=[rapor.DURUM["iyi"], rapor.DURUM["uyari"], "#d9d9d9"],
             labels=["GELDİ", "GEÇ GELDİ", "bekleniyor → 30. dk'da GELMEDİ"])
ax.plot(c1.gecen_sn / 60, c1.cikan, color=rapor.KATEGORIK[0], lw=2, label="çıkış okutan")
ax.axvline(30, color=rapor.MUREKKEP, lw=1, ls="--")
ax.set_xlabel("başlangıçtan itibaren dakika"); ax.set_ylabel("öğrenci sayısı")
ax.set_xlim(-10, 62); ax.set_ylim(0, len(ders))
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=8)
ax.set_title("Oturum 1 — tablonun canlı güncellenmesi (30 sn aralıkla; site Adım 8'de aynı veriyi gösterecek)",
             loc="left", fontsize=10)
fig.savefig(K / "canli_tablo.png")
plt.close(fig)

# Grafik 3: 5 oturum sonunda devamsızlık
dvs = dv.copy()
dvs["toplam"] = dvs.toplam_devamsizlik.astype(float)
dvs = dvs.sort_values("toplam")
fig, ax = plt.subplots(figsize=(9, 6.2))
ax.barh([f"{n[-2:]} {a} {s}" for n, a, s in zip(dvs.index, dvs.ad, dvs.soyad)], dvs.toplam,
        color=rapor.KATEGORIK[0], height=0.65)
for i, v in enumerate(dvs.toplam):
    ax.text(v + 0.05, i, f"{v:g}", va="center", fontsize=7, color=rapor.MUREKKEP)
ax.tick_params(axis="y", labelsize=7)
ax.set_xlabel("toplam devamsızlık (geldi 0 / 0,5 · geç 0,5 / 1 · yalnız çıkış 0,5 · gelmedi 1 — çıkış okuttu / okutmadı)")
ax.set_title(f"{N_OTURUM} oturum sonunda devamsizlik.csv", loc="left", fontsize=10)
fig.savefig(K / "devamsizlik.png")
plt.close(fig)

# Oturum 1 tablosu (dosyanın kendisi)
t1 = tablolar[0][["numara", "ad", "soyad", "durum", "saat", "devamsizlik", "cikis_saati"]].values.tolist()
md_t1 = rapor.tablo_kaydet(t1, ["numara", "ad", "soyad", "durum", "saat", "devamsizlik", "cikis_saati"], K / "oturum1_tablosu.csv")
rapor.tablo_png([[*r[:3], {"GELDI": "✓ GELDİ", "GEC_GELDI": "! GEÇ GELDİ", "GELMEDI": "✗ GELMEDİ",
                   "YALNIZ_CIKIS": "! YALNIZ ÇIKIŞ"}[r[3]], r[4], r[6], r[5]]
                 for r in t1], ["Numara", "Ad", "Soyad", "Durum", "Giriş", "Çıkış", "Devamsızlık"], K / "oturum1_tablosu.png",
                f"Oturum 1 — {dosyalar[0].name}", durum_sutunu=3, genislikler=[1.1, 1.0, 1.1, 1.2, 0.9, 0.9, 1.0])

# OLED ekranları
ekr = [("e_geldi.png", ["Ahmet Yılmaz", "99011001", "GELDİ", "13:04"], "YESIL", "", "Geldi"),
       ("e_gec.png", ["Ayşe Demir", "99011002", "GEÇ GELDİ (0,5)", "13:21"], "SARI", "iki kısa", "Geç geldi"),
       ("e_zaten.png", ["Ahmet Yılmaz", "Zaten kayıtlı:", "GELDİ 13:04", "13:06"], "SARI", "", "Tekrar okutma"),
       ("e_disari.png", ["Melis Bozkurt", "Bu derse kayıtlı", "değilsiniz", "13:07"], "KIRMIZI", "ALARM",
        "Başka dersin öğrencisi"),
       ("e_bekleme.png", ["YOKLAMA BLM4021", "Gelen 22/30 Geç 3", "Geç: 9 dk kaldı", "13:21"], "SONUK_MAVI", "",
        "Yoklama bekleme ekranı"),
       ("e_cikis_bek.png", ["YOKLAMA BLM4021", "Gelen 24/30 Geç 5", "ÇIKIŞ: 18 dk (7)", "13:42"], "SONUK_MAVI", "",
        "Çıkış okutması açık (7 kişi çıktı)"),
       ("e_cikis.png", ["Ahmet Yılmaz", "99011001", "ÇIKIŞ ALINDI", "13:42"], "YESIL", "", "Çıkış okutması"),
       ("e_yalniz.png", ["Zeynep Şahin", "Girişiniz yok", "YALNIZ ÇIKIŞ (0,5)", "13:43"], "SARI", "iki kısa",
        "Girişi olmayan çıkış okuttu"),
       ("e_kapandi.png", ["YOKLAMA KAPANDI", "BLM4021", "Gelmeyen: 6", "Çıkış okutan: 20"], "MAVI", "iki kısa",
        "Bitişten 10 dk sonra")]
for f, s, l, b, bas in ekr:
    oled.ekran(s, K / f, led=l, bip=b, baslik=bas)
oled.ekranlar_yan_yana([K / e[0] for e in ekr], K / "ekranlar.png")
for e in ekr:
    (K / e[0]).unlink()

kural_md = rapor.tablo_kaydet([["başlangıçtan önce – 15:00", "GELDİ", "0", "Yeşil"],
                               ["15:00 – 30:00", "GEÇ GELDİ", "0,5", "Sarı + iki kısa bip"],
                               ["30:00", "giriş kapanır, okutmayanlar GELMEDİ (oturum açık kalır)", "1", "—"],
                               ["bitiş −15 dk … +10 dk", "ÇIKIŞ ALINDI (okutmayana +0,5)", "—", "Yeşil"],
                               ["aynı sürede, girişi olmayan", "YALNIZ ÇIKIŞ", "0,5", "Sarı + iki kısa bip"],
                               ["30. dk'dan sonra ders erken bitirilirse", "çıkış hemen açılır, 15 dk sonra oturum kapanır", "—",
                                "Mavi + iki kısa bip"],
                               ["bitiş +10 dk", "oturum kendiliğinden kapanır", "—", "Mavi + iki kısa bip"],
                               ["ikinci okutma", "Zaten kayıtlı (değişmez)", "—", "Sarı"],
                               ["derse kayıtlı değil / eşleşme yok", "kayıt yok", "—", "Kırmızı yanıp söner + alarm"]],
                              ["Okutma zamanı", "Karar", "Devamsızlık", "Geri bildirim"], K / "kurallar.csv")

rapor.rapor_yaz(K, "Adım 5 — Ders Yoklama Modu", [
    "## Ne yapıldı\n"
    "- `lib/cekirdek/ders_yoklama.{h,cpp}`: saf kural `yoklamaKurali()`, tablo, dosyalar. Site ders + **başlangıç saati** "
    "gönderir (`yoklama_baslat`), oturum o saate göre işler; 30. dakikada giriş kapanır, "
    "çıkış okutması bitişten 15 dk önce açılır, oturum **bitişten 10 dk sonra** kapanır (V4). Ders en az 50 dk "
    "olacak şekilde başlatılır; `ders_erken_bitir` en erken 30. dakikada, çıkış 15 dk açık kalır (DonanımV1).\n"
    "- Dosyalar: `/<DERS>/yoklama_<YYYYMMDD_HHMM>.csv` (numara;ad;soyad;durum;saat;devamsizlik;cikis_saati) **her okutmada** yeniden "
    "yazılır (önce dosya, sonra geri bildirim); kapanışta `/<DERS>/devamsizlik.csv` (dönem toplamı) güncellenir.\n"
    "- `Cihaz`: DERS modu, `yoklama_baslat` / `oturum_bitir` komutları, bekleme ekranında canlı sayaç, `YOKLAMA` olayları "
    "(siteye canlı akış bunlardan olacak), `/oturum.json` ile **elektrik kesilse de oturum sürer**.\n"
    "- Bulunan hata: yeniden başlatmada `devamEt()` tabloyu okumadan önce eziyordu — birim testi yakaladı, düzeltildi.",
    f"## Kurallar\n{kural_md}\n![ekranlar](ekranlar.png)",
    f"## Birim testleri\n{rapor.ozet_satiri(testler)}\n\n{md_test}\n![birim](birim_testleri.png)",
    f"## 5 haftalık simülasyon\nBLM4021 (30 öğrenci); her oturumda geliş: %65 zamanında (−8..15 dk), %20 geç, "
    f"%5 giriş kapandıktan sonra (30–40. dk; 35'ten sonrası yalnız çıkış sayılır), %10 gelmez; ayrıca 3 tekrar okutma, 2 başka ders öğrencisi, 1 kayıtsız parmak. Ders 50 dk; girenlerin "
    f"%75'i çıkış okutur, %10'u çıkış açılmadan dener, %15'i okutmaz.\n\n"
    f"{md_oz}\n\n{md_k}\n![kontroller](kontroller.png)\n\n![çizelge](oturum1_zaman_cizelgesi.png)\n\n"
    "![canlı](canli_tablo.png)\n\n![devamsızlık](devamsizlik.png)",
    f"### Oturum 1 yoklama dosyası\n![tablo](oturum1_tablosu.png)",
])
print("Birim:", rapor.ozet_satiri(testler))
for k in kontroller:
    print(k)
