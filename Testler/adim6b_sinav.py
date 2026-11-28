"""Adım 6b — Sınav Modu testi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim6b_sinav.py
1) Birim testleri (test_07_sinav)
2) Sanal cihazda BLM4021 için 4 ardışık sınav (30 öğrenci, 5×7 salon): erken / pencere içi / geç / gelmeyen,
   tekrar okutma, başka ders, kayıtsız parmak. Oluşan dosyalar Python'da bağımsız denetlenir.
Çıktılar: Testler/Çıktılar/6b_SinavModu/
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

K = rapor.cikti_klasoru("6b_SinavModu")
VERI = Path(__file__).parent / "veri" / "sentetik_ogrenciler.csv"
N_SINAV, SAT, SUT = 4, 5, 7

testler, _, ham = rapor.pio_test("test_07_sinav")
(K / "birim_test_cikti.txt").write_text(ham, encoding="utf-8")
md_test = rapor.tablo_kaydet(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.csv")
rapor.tablo_png(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.png",
                "Adım 6b — Sınav Modu birim testleri", durum_sutunu=1, genislikler=[3.2, 1.0, 1.6])

rapor.sim_derle()
SIM = K / "simulasyon"
if SIM.exists():
    shutil.rmtree(SIM)
cikti = subprocess.run([str(rapor.FIRMWARE / ".pio/build/sim/program"), "deney", "sinav", str(VERI), str(SIM),
                        str(N_SINAV), str(SAT), str(SUT), "42"], check=True, capture_output=True, text=True).stdout
(K / "simulasyon_cikti.txt").write_text(cikti, encoding="utf-8")
oku = lambda p: pd.read_csv(p, sep=";", dtype=str, keep_default_na=False)  # noqa: E731
plan, olay = oku(SIM / "plan.csv"), oku(SIM / "olaylar.csv")
plan["sinav"] = plan.sinav.astype(int)
plan["plan_sn"] = pd.to_numeric(plan.plan_sn, errors="coerce")
olay["sinav"] = olay.sinav.astype(int)
olay["gecen_sn"] = olay.gecen_sn.astype(int)
D = SIM / "cihaz" / "BLM4021"
sinav_dosyalari = sorted(p for p in D.glob("sinav_2*.csv") if not p.name.endswith("_plan.csv"))
plan_dosyalari = sorted(D.glob("sinav_2*_plan.csv"))


def koltuk_no(ad):
    return (ord(ad[0]) - 65) * SUT + int(ad[1:]) - 1


def komsu(k):
    r, c = divmod(k, SUT)
    return [k + d for d, ok in [(-1, c > 0), (1, c < SUT - 1), (-SUT, r > 0), (SUT, r < SAT - 1)] if ok]


kontroller = []


def kontrol(ad, kosul, ayrinti=""):
    kontroller.append([ad, "GEÇTİ" if kosul else "KALDI", ayrinti])


sn = olay[olay.tur == "SINAV"]
gir = sn[sn.durum == "GIRDI"]
kontrol("S1 GİRDİ yalnız pencere içinde (−15:00 ≤ t < +5:00)", gir.gecen_sn.between(-900, 299).all(),
        f"{len(gir)} giriş, en erken {gir.gecen_sn.min()} sn, en geç {gir.gecen_sn.max()} sn")
kontrol("S2 Açılmadan önce okutma → HENUZ_ACILMADI",
        (sn[sn.durum == "HENUZ_ACILMADI"].gecen_sn < -900).all() and
        (sn.durum == "HENUZ_ACILMADI").sum() == (plan.tur == "erken").sum(), f"{(sn.durum == 'HENUZ_ACILMADI').sum()} okutma")
gec_sonra = olay[(olay.tur == "TANIMA") & (olay.gecen_sn >= 300)]
kontrol("S3 +5 dk'da kapanış; geç gelen sınava alınmaz", (olay[olay.durum == "SINAV_KAPANDI"].gecen_sn.between(300, 302)).all()
        and len(gec_sonra) == (plan.tur == "gec").sum(), f"{len(gec_sonra)} geç okutma reddedildi")
zaten = sn[sn.durum == "ZATEN_VAR"]
ilk_koltuk = {(r.sinav, r.numara): r.koltuk for r in gir.itertuples()}
kontrol("S4 Tekrar okutmada aynı koltuk gösterilir",
        all(ilk_koltuk.get((r.sinav, r.numara)) == r.koltuk for r in zaten.itertuples()), f"{len(zaten)} tekrar")

ok_plan, ok_tekil, ok_gelmedi = True, True, True
for e, (sd, pd_) in enumerate(zip(sinav_dosyalari, plan_dosyalari), start=1):
    t, p = oku(sd), oku(pd_)
    pmap = dict(zip(p.numara, p.koltuk))
    g = t[t.durum == "GIRDI"]
    ok_plan &= all(pmap[r.numara] == r.koltuk for r in g.itertuples())
    ok_plan &= all(ilk_koltuk[(e, r.numara)] == r.koltuk for r in g.itertuples())
    ok_tekil &= g.koltuk.is_unique and p.koltuk.is_unique
    ok_gelmedi &= (t[t.durum == "GELMEDI"].koltuk == "").all()
kontrol("S5 Her girenin koltuğu = sınav başında hazırlanan plandaki koltuğu", ok_plan)
kontrol("S6 Aynı koltuğa iki öğrenci yok", ok_tekil)
kontrol("S7 Gelmeyenin koltuğu tabloya yazılmaz", ok_gelmedi)

# Bağımsız çakışma denetimi ve geçmiş dosyası
gecmis, satir_cak, duzenler = set(), [], []
beklenen_gecmis = set()
for e, sd in enumerate(sinav_dosyalari, start=1):
    t = oku(sd)
    yer = {koltuk_no(r.koltuk): r.numara for r in t[t.durum == "GIRDI"].itertuples()}
    ciftler = {tuple(sorted((n, yer[j]))) for k, n in yer.items() for j in komsu(k) if j in yer}
    cak = ciftler & gecmis
    satir_cak.append([e, sd.name, len(yer), len(ciftler), len(gecmis), len(cak)])
    duzenler.append((e, yer, cak))
    gecmis |= ciftler
    beklenen_gecmis |= {(a, b, sd.stem.replace("sinav_", "")) for a, b in ciftler}
gd = oku(D / "sinav_gecmisi.csv")
dosya_gecmis = set(zip(gd.numara1, gd.numara2, gd.sinav))
kontrol("S8 Oturanlar arasında önceki sınav komşusu yok (her sınav, bağımsız hesap)",
        all(s[5] == 0 for s in satir_cak), " / ".join(f"sınav {s[0]}: {s[5]}" for s in satir_cak))
kontrol("S9 sinav_gecmisi.csv = oturanların tüm komşu çiftleri", dosya_gecmis == beklenen_gecmis,
        f"{len(dosya_gecmis)} çift")
kontrol("S10 Başka ders / kayıtsız parmak reddedildi",
        (sn.durum == "DERSTE_YOK").sum() == N_SINAV and (sn.durum == "TANINMADI").sum() == N_SINAV)
md_k = rapor.tablo_kaydet(kontroller, ["Kontrol", "Durum", "Ayrıntı"], K / "kontroller.csv")
rapor.tablo_png(kontroller, ["Kontrol", "Durum", "Ayrıntı"], K / "kontroller.png",
                f"Adım 6b — {N_SINAV} sınavlık simülasyon: bağımsız kontroller", durum_sutunu=1,
                genislikler=[4.6, 0.9, 3.2])
md_c = rapor.tablo_kaydet(satir_cak, ["Sınav", "Dosya", "Giren", "Komşu çifti", "Önceki geçmiş çifti", "Çakışma"],
                          K / "sinav_cakismalari.csv")

# Izgaralar
fig, axes = plt.subplots(1, N_SINAV, figsize=(4.2 * N_SINAV, 3.6))
for ax, (e, yer, cak) in zip(axes, duzenler):
    ax.set_xlim(-0.5, SUT - 0.5); ax.set_ylim(SAT - 0.5, -0.5); ax.grid(False)
    ax.set_xticks(range(SUT)); ax.set_xticklabels(range(1, SUT + 1), fontsize=7)
    ax.set_yticks(range(SAT)); ax.set_yticklabels([chr(65 + i) for i in range(SAT)], fontsize=7)
    for s in ax.spines.values():
        s.set_visible(False)
    kotu = {n for c in cak for n in c}
    for k in range(SAT * SUT):
        r, c = divmod(k, SUT)
        n = yer.get(k)
        ax.add_patch(plt.Rectangle((c - 0.45, r - 0.42), 0.9, 0.84,
                                   color=rapor.DURUM["kritik"] if n in kotu else (rapor.SIRALI[0] if n else "#f3f3f3")))
        if n:
            ax.text(c, r, n[-2:], ha="center", va="center", fontsize=8, color=rapor.MUREKKEP)
    ax.set_title(f"Sınav {e}: {len(yer)} giren, {'✓ çakışma yok' if not cak else f'✗ {len(cak)}'}", loc="left",
                 fontsize=9)
fig.suptitle("Sınavlara göre gerçek oturma düzenleri (gri: boş / gelmeyen koltuğu) — kırmızı olsaydı önceki "
             "sınavdaki komşusuyla yan yana / önde-arkada olurdu", x=0.01, ha="left", fontsize=10, weight="bold")
fig.tight_layout()
fig.savefig(K / "sinav_duzenleri.png")
plt.close(fig)

# Sınav 1 giriş çizelgesi
RENK = {"GIRDI": rapor.DURUM["iyi"], "ZATEN_VAR": rapor.IKINCIL, "HENUZ_ACILMADI": rapor.DURUM["uyari"],
        "DERSTE_YOK": rapor.DURUM["ciddi"], "TANINMADI": rapor.DURUM["kritik"], "TANINDI": rapor.KATEGORIK[6]}
AD = {"GIRDI": "girdi + koltuk", "ZATEN_VAR": "tekrar (aynı koltuk)", "HENUZ_ACILMADI": "giriş henüz açılmadı",
      "DERSTE_YOK": "derse kayıtlı değil", "TANINMADI": "eşleşme yok", "TANINDI": "giriş kapandıktan sonra"}
o1 = olay[(olay.sinav == 1) & olay.tur.isin(["SINAV", "TANIMA"])]
fig, ax = plt.subplots(figsize=(11, 3.8))
ax.axvspan(-15, 5, color=rapor.DURUM["iyi"], alpha=0.08)
for x, t in [(-15, "giriş açılır (−15)"), (0, "sınav 10:00"), (5, "giriş kapanır (+5)")]:
    ax.axvline(x, color=rapor.EKSEN, lw=1.2)
    ax.text(x + 0.2, 1.02, t, transform=ax.get_xaxis_transform(), fontsize=8, color=rapor.IKINCIL)
for d, g in o1.groupby("durum"):
    ax.scatter(g.gecen_sn / 60, [0.5 + (hash(n) % 100) / 110 if n else 0.05 for n in g.numara], s=40,
               color=RENK.get(d, "k"), label=AD.get(d, d), edgecolor="white", lw=1.2, zorder=3)
ax.set_yticks([]); ax.set_xlabel("sınav başlangıcına göre dakika"); ax.set_xlim(-26, 12)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, fontsize=8)
ax.set_title("Sınav 1 — okutmalar ve kararlar", loc="left", fontsize=10, pad=18)
fig.savefig(K / "sinav1_cizelgesi.png")
plt.close(fig)

# OLED ekranları
ornek = gir.iloc[0]
ad_soyad = {r.numara: f"{r.ad} {r.soyad}" for r in oku(VERI).itertuples()}
ekr = [("e1.png", [ad_soyad[ornek.numara], ornek.numara + "  Koltuk:"], ornek.koltuk, "YESIL", "", "Giriş — koltuk"),
       ("e2.png", [ad_soyad[ornek.numara], "Zaten girdiniz:"], ornek.koltuk, "SARI", "", "Tekrar okutma"),
       ("e3.png", ["Ece Korkmaz", "Sınav girişi", "09:45'de açılır", "09:38"], "", "SARI", "iki kısa", "Erken gelen"),
       ("e4.png", ["Berk Sezer", "Sınav girişi", "kapandı", "10:07"], "", "KIRMIZI", "ALARM", "Geç gelen"),
       ("e5.png", ["SINAV BLM4021", "Giren 21/30", "Giriş: 3 dk kaldı", "10:02"], "", "SONUK_MAVI", "",
        "Sınav bekleme ekranı"),
       ("e6.png", ["SINAV GİRİŞİ", "KAPANDI", "BLM4021 Gelmeyen: 4", ""], "", "MAVI", "iki kısa", "+5 dakika")]
for f, s, b, led, bip, bas in ekr:
    oled.ekran(s, K / f, buyuk=b, led=led, bip=bip, baslik=bas)
oled.ekranlar_yan_yana([K / e[0] for e in ekr], K / "ekranlar.png")
for e in ekr:
    (K / e[0]).unlink()

dosya_listesi = "\n".join(p.name for p in sorted(D.iterdir()))
ornek_tablo = "\n".join(sinav_dosyalari[0].read_text(encoding="utf-8").splitlines()[:8])
rapor.rapor_yaz(K, "Adım 6b — Sınav Modu", [
    "## Ne yapıldı\n"
    "- `lib/cekirdek/sinav.{h,cpp}`: giriş penceresi `sinavPenceresi()` (başlangıçtan **15 dk önce → 5 dk sonra**), "
    "sınav başında **plan** (Adım 6a, o dersin `sinav_gecmisi.csv`'si ile), okutma = yoklama + plandaki koltuk, "
    "+5 dk'da otomatik kapanış: gelmeyenler GELMEDİ, oturanların komşu çiftleri geçmişe eklenir.\n"
    "- Her dersin **Ders Yoklama** ve **Sınav** modu ayrı dosyalarla: `/<DERS>/yoklama_*.csv`, `/<DERS>/sinav_*.csv`, "
    "`/<DERS>/sinav_*_plan.csv`, `/<DERS>/sinav_gecmisi.csv`.\n"
    "- `Cihaz`: `sinav_baslat {ders, baslangic, satir, sutun}`, `oturum_bitir`; OLED'de koltuk **büyük punto**; "
    "`/oturum.json` ile yeniden başlatmada aynı plan ve girenler korunur.",
    "![ekranlar](ekranlar.png)",
    f"## Birim testleri\n{rapor.ozet_satiri(testler)}\n\n{md_test}\n![birim](birim_testleri.png)",
    f"## Simülasyon: {N_SINAV} ardışık sınav, {SAT}×{SUT} salon, 30 öğrenci\n"
    "%85 pencere içinde gelir, %5 erken gelip reddedilir ve sonra tekrar gelir, %5 geç kalır, %5 gelmez; ayrıca 3 tekrar "
    "okutma, 1 başka ders öğrencisi, 1 kayıtsız parmak.\n\n"
    f"```\n{cikti.strip()}\n```\n\n{md_k}\n![kontroller](kontroller.png)\n\n{md_c}\n\n"
    "![düzenler](sinav_duzenleri.png)\n\n![çizelge](sinav1_cizelgesi.png)",
    f"### Cihazdaki ders klasörü\n```\n{dosya_listesi}\n```\n### `{sinav_dosyalari[0].name}` (ilk satırlar)\n```\n"
    f"{ornek_tablo}\n```",
])
print("Birim:", rapor.ozet_satiri(testler))
for k in kontroller:
    print(k)
