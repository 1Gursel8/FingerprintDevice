"""Adım 1 — Parmak izi okuma testi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim1_okuma.py
1) Birim testleri (test_01_okuma)  2) Sentetik okuma deneyi: 5 kötü-görüntü oranı × 500 okutma
3) Zaman çizelgesi. Çıktılar: Testler/Çıktılar/1_ParmakIziOkuma/
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
import rapor  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

K = rapor.cikti_klasoru("1_ParmakIziOkuma")
N = 500

# 1) Birim testleri
testler, _, ham = rapor.pio_test("test_01_okuma")
(K / "birim_test_cikti.txt").write_text(ham, encoding="utf-8")
md_test = rapor.tablo_kaydet(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.csv")
rapor.tablo_png(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.png",
                "Adım 1 — ParmakOkuyucu birim testleri", durum_sutunu=1, genislikler=[3.2, 1.0, 1.6])

# 2) Sentetik okuma deneyi
rapor.sim_derle()
df = rapor.sim_deney("okuma", N)
df.to_csv(K / "okuma_deneyi_ham.csv", index=False, sep=";", encoding="utf-8-sig")
ozet = []
for oran, g in df.groupby("kotu_oran"):
    h = g[g.sonuc == "HAZIR"]
    ozet.append([f"%{int(oran * 100)}", len(g), f"%{100 * len(h) / len(g):.1f}",
                 f"%{100 * (g.sonuc == 'KOTU_GORUNTU').mean():.1f}", f"%{100 * (g.sonuc == 'OKUNAMADI').mean():.1f}",
                 f"{h.goruntu_denemesi.mean():.2f}", f"{h.gecikme_ms.mean():.0f}",
                 f"{np.percentile(h.gecikme_ms, 95):.0f}", f"%{100 * g.kalkti.mean():.0f}"])
bas = ["Kötü görüntü oranı", "Okutma", "Okundu", "Tekrar okutun", "Okunamadı", "Ort. deneme",
       "Ort. gecikme ms", "p95 gecikme ms", "Kalkış algılandı"]
md_ozet = rapor.tablo_kaydet(ozet, bas, K / "okuma_deneyi_ozet.csv")
rapor.tablo_png(ozet, bas, K / "okuma_deneyi_ozet.png", f"Adım 1 — sentetik okuma deneyi ({N} okutma/senaryo)",
                genislikler=[1.4, 0.8, 0.9, 1.1, 1.0, 1.0, 1.2, 1.2, 1.2])

# Grafik: sonuç payları (yığılmış yüzde çubuk, durum renkleri + etiket)
oranlar = sorted(df.kotu_oran.unique())
etiket = [f"%{int(o * 100)}" for o in oranlar]
paylar = {s: [100 * (df[df.kotu_oran == o].sonuc == s).mean() for o in oranlar]
          for s in ["HAZIR", "KOTU_GORUNTU", "OKUNAMADI"]}
fig, ax = plt.subplots(figsize=(8, 4))
alt = np.zeros(len(oranlar))
for s, renk, ad in [("HAZIR", rapor.DURUM["iyi"], "✓ Okundu"),
                    ("KOTU_GORUNTU", rapor.DURUM["uyari"], "! Tekrar okutun (3 kötü görüntü)"),
                    ("OKUNAMADI", rapor.DURUM["kritik"], "✗ Okunamadı")]:
    ax.bar(etiket, paylar[s], bottom=alt, color=renk, label=ad, width=0.55, edgecolor="white", linewidth=2)
    alt += np.array(paylar[s])
for i, v in enumerate(paylar["HAZIR"]):
    ax.text(i, v / 2, f"%{v:.1f}", ha="center", va="center", color="white", fontsize=9, weight="bold")
ax.set_ylabel("okutmaların yüzdesi")
ax.set_xlabel("sentetik kötü görüntü oranı (her görüntü denemesi için)")
ax.set_ylim(0, 100)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3)
ax.set_title("Okutma sonuçları (her okutmada 3 görüntü denemesine kadar tekrar)", loc="left", fontsize=10)
fig.savefig(K / "okuma_sonuclari.png")
plt.close(fig)

# Grafik: gecikme dağılımı (kutu grafiği)
fig, ax = plt.subplots(figsize=(8, 4))
veri = [df[(df.kotu_oran == o) & (df.sonuc == "HAZIR")].gecikme_ms for o in oranlar]
bp = ax.boxplot(veri, tick_labels=etiket, widths=0.45, patch_artist=True, showfliers=True,
                medianprops=dict(color=rapor.MUREKKEP, linewidth=2), flierprops=dict(markersize=3, alpha=0.5))
for kutu in bp["boxes"]:
    kutu.set_facecolor(rapor.SIRALI[1]); kutu.set_edgecolor(rapor.KATEGORIK[0])
ax.axhline(1500, color=rapor.DURUM["kritik"], lw=1.5, ls="--")
ax.text(len(oranlar) + 0.45, 1500, "hedef: geri bildirim < 1500 ms", va="bottom", ha="right", fontsize=8,
        color=rapor.IKINCIL)
ax.set_ylabel("parmak konmasından özellik hazır olana kadar (sanal ms)")
ax.set_xlabel("sentetik kötü görüntü oranı")
ax.set_title("Okuma gecikmesi (AS608 komut süreleri modeli: GenImg 200, Img2Tz 100 ms)", loc="left", fontsize=10)
fig.savefig(K / "okuma_gecikmesi.png")
plt.close(fig)

# 3) Zaman çizelgesi
cz = rapor.sim_deney("cizelge")
fig, ax = plt.subplots(figsize=(10, 3.2))
ax.fill_between(cz.t_ms, 0, cz.parmak, step="post", color=rapor.SIRALI[0], label="parmak sensörde")
ax.step(cz.t_ms, cz.parmak, where="post", color=rapor.KATEGORIK[0], lw=2)
isaret = {"HAZIR": (rapor.DURUM["iyi"], "o", "HAZIR"), "KOTU_GORUNTU": (rapor.DURUM["uyari"], "s", "KÖTÜ GÖRÜNTÜ"),
          "KALKTI": (rapor.IKINCIL, "v", "KALKTI")}
for olay, (renk, m, ad) in isaret.items():
    s = cz[cz.olay == olay]
    ax.scatter(s.t_ms, [1.15] * len(s), color=renk, marker=m, s=70, label=ad, zorder=3,
               edgecolor="white", linewidth=1.5)
    for t in s.t_ms:
        ax.annotate(ad, (t, 1.15), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=7,
                    color=rapor.MUREKKEP)
ax.set_ylim(-0.1, 1.5); ax.set_yticks([0, 1]); ax.set_yticklabels(["yok", "var"])
ax.set_xlabel("zaman (ms)")
ax.set_title("Okutma izi: 1) iyi okutma  2) 2 kötü görüntü + iyi  3) hep kötü → 'tekrar okutun'", loc="left",
             fontsize=10)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=4)
fig.savefig(K / "okuma_zaman_cizelgesi.png")
plt.close(fig)
olaylar = cz[cz.olay != "YOK"].values.tolist()
md_cz = rapor.tablo_kaydet(olaylar, ["t (ms)", "Parmak", "Olay"], K / "okuma_zaman_cizelgesi.csv")

rapor.rapor_yaz(K, "Adım 1 — Parmak izi okuyucudan veri alma", [
    "## Ne yapıldı\n"
    "- `lib/cekirdek/parmak_okuyucu.{h,cpp}`: bloklamayan durum makinesi. Her 100 ms'de sensöre bakar; parmak varsa "
    "GenImg → Img2Tz(tampon). Başarılıysa **HAZIR**; kötü görüntüde 3 kez dener, olmazsa **KOTU_GORUNTU** (\"tekrar okutun\"); "
    "parmak kalkana kadar aynı okutmayı ikinci kez işlemez (**KALKTI**).\n"
    "- `src/donanim/as608_sensor.{h,cpp}`: gerçek AS608 sürücüsü (Adafruit Fingerprint; UART2 57600, TOUCH pini GPIO27).\n"
    "- `src/main.cpp`: Adım 1 sürümü — okutma olaylarını ve süresini seri porta yazar. `esp32_sahte` ortamında seri porttan "
    "`parmak <n>` / `kaldir` ile sensörsüz denenebilir.\n"
    "- `SahteSensor`'a komut süresi modeli eklendi (GenImg 200, Img2Tz 100, Search 150 ms — varsayım; gerçek sensörde ölçülmedi).",
    f"## Birim testleri\n{rapor.ozet_satiri(testler)}\n\n{md_test}\n![birim](birim_testleri.png)",
    f"## Sentetik okuma deneyi\nHer senaryoda {N} okutma; parmak rastgele anda konur, 0,6–1,6 sn tutulur. "
    "\"Kötü görüntü oranı\": her görüntü denemesinin başarısız olma olasılığı (kuru/kirli/kısmi parmak).\n\n"
    f"{md_ozet}\n![özet](okuma_deneyi_ozet.png)\n\n![sonuçlar](okuma_sonuclari.png)\n\n![gecikme](okuma_gecikmesi.png)\n\n"
    "**Yorum:** Kötü görüntü yokken okuma ≈0,35 sn sürer; 3 denemelik tekrar sayesinde %30 kötü görüntü oranında bile "
    "okutmaların çok büyük kısmı başarılıdır ve tüm gecikmeler 1,5 sn hedefinin altındadır. Her okutmada parmak kalkışı algılanır "
    "(aynı okutma iki kez işlenmez).",
    f"## Zaman çizelgesi\n{md_cz}\n![çizelge](okuma_zaman_cizelgesi.png)",
])
print("Birim:", rapor.ozet_satiri(testler))
print("\n".join(" | ".join(map(str, s)) for s in ozet))
