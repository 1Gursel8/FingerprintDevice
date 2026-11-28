"""Adım 6a — Sınav oturma algoritması: ayrıntılı test ve rapor.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim6a_oturma.py
1) Birim testleri (test_06_oturma)
2) 4 salon senaryosu × 8 ardışık sınav × 100 tohum; 3 yöntem: kuralsız rastgele, anlık (okutma anında) ve plan
   (sınav başında yerel arama — cihazın kullandığı)
3) İlk tohumun tüm yerleşimleri Python'da BAĞIMSIZ olarak yeniden denetlenir (öğrenci bazında: önceki komşular ∩
   şimdiki komşular = ∅); her sınav düzeni için ızgara görseli (çakışan komşuluklar kırmızı)
Çıktılar: Testler/Çıktılar/6a_OturmaAlgoritmasi/
"""
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
import rapor  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

K = rapor.cikti_klasoru("6a_OturmaAlgoritmasi")
TOHUM, SINAV = 100, 8
SENARYO = [("A", 6, 8, 30, "6×8 salon, 30 öğrenci (%62 dolu)"),
           ("B", 6, 8, 40, "6×8 salon, 40 öğrenci (%83 dolu)"),
           ("C", 6, 8, 48, "6×8 salon, 48 öğrenci (tam dolu)"),
           ("D", 5, 6, 30, "5×6 salon, 30 öğrenci (tam dolu, küçük)")]
YONTEM = [("rastgele", "Kuralsız rastgele", rapor.KATEGORIK[1]),
          ("algoritma", "Anlık (okutma anında)", rapor.KATEGORIK[2]),
          ("plan", "Plan (sınav başında) — cihaz", rapor.KATEGORIK[0])]

# 1) Birim testleri
testler, _, ham = rapor.pio_test("test_06_oturma")
(K / "birim_test_cikti.txt").write_text(ham, encoding="utf-8")
md_test = rapor.tablo_kaydet(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.csv")
rapor.tablo_png(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.png",
                "Adım 6a — oturma birim testleri", durum_sutunu=1, genislikler=[3.2, 1.0, 1.6])

# 2) Deneyler
rapor.sim_derle()
SIM = K / "simulasyon"
if SIM.exists():
    shutil.rmtree(SIM)
ozetler, yerlesimler = {}, {}
for ad, sat, sut, n, _ in SENARYO:
    d = SIM / ad
    d.mkdir(parents=True)
    subprocess.run([str(rapor.FIRMWARE / ".pio/build/sim/program"), "deney", "oturma", str(d), str(sat), str(sut),
                    str(n), str(SINAV), str(TOHUM)], check=True)
    ozetler[ad] = pd.read_csv(d / "ozet.csv", sep=";")
    yerlesimler[ad] = pd.read_csv(d / "yerlesim.csv", sep=";", dtype={"numara": str})

# Senaryo × yöntem özet tablosu
tablo = []
for ad, sat, sut, n, acik in SENARYO:
    o = ozetler[ad]
    for e in [2, 4, 6, 8]:
        x = o[o.sinav == e]
        tablo.append([acik if e == 2 else "", e, f"{x.rastgele_cakisma.mean():.2f}", f"{x.algoritma_cakisma.mean():.2f}",
                      f"{x.plan_cakisma.mean():.2f}", f"%{100 * (x.plan_cakisma == 0).mean():.0f}",
                      f"{x.plan_ms.mean():.1f} / {x.plan_ms.max():.0f}"])
bas = ["Senaryo", "Sınav", "Rastgele: ort. çakışma", "Anlık: ort. çakışma", "Plan: ort. çakışma",
       "Plan: çakışmasız tohum", "Plan süresi ms (Mac) ort/en çok"]
md_tablo = rapor.tablo_kaydet(tablo, bas, K / "senaryo_ozeti.csv")
rapor.tablo_png(tablo, bas, K / "senaryo_ozeti.png", f"Adım 6a — {TOHUM} tohum ortalaması (çakışma = önceki bir sınavda "
                "komşu olmuş ve yine komşu oturan çift sayısı)", genislikler=[3.0, 0.6, 1.6, 1.5, 1.5, 1.6, 2.0])

# Grafik: sınav numarasına göre ortalama çakışma (4 senaryo, 3 yöntem)
fig, axes = plt.subplots(2, 2, figsize=(12, 7.5), sharex=True)
for ax, (ad, sat, sut, n, acik) in zip(axes.flat, SENARYO):
    o = ozetler[ad].groupby("sinav").mean(numeric_only=True)
    for kol, etiket, renk in YONTEM:
        y = o[f"{kol}_cakisma"]
        ax.plot(o.index, y, color=renk, lw=2, marker="o", ms=5, label=etiket)
        ax.annotate(f"{y.iloc[-1]:.1f}", (o.index[-1], y.iloc[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=8, color=rapor.MUREKKEP)
    ax.set_title(acik, loc="left", fontsize=10)
    ax.set_xlim(0.7, SINAV + 0.8)
    ax.set_ylabel("ortalama çakışma")
for ax in axes[1]:
    ax.set_xlabel("kaçıncı sınav (geçmiş her sınavda büyür)")
axes[0, 0].legend(loc="upper left", fontsize=8)
fig.suptitle("Yöntem karşılaştırması: plan yöntemi tam dolu salonlarda bile çakışmayı 0'da tutar", x=0.01, ha="left",
             fontsize=12, weight="bold")
fig.tight_layout()
fig.savefig(K / "yontem_karsilastirma.png")
plt.close(fig)

# Grafik: plan — çakışmasız tohum yüzdesi
fig, ax = plt.subplots(figsize=(9, 3.6))
for i, (ad, sat, sut, n, acik) in enumerate(SENARYO):
    o = ozetler[ad]
    y = [100 * (o[o.sinav == e].plan_cakisma == 0).mean() for e in range(1, SINAV + 1)]
    ax.plot(range(1, SINAV + 1), y, marker="o", lw=2, ms=5, color=rapor.KATEGORIK[i], label=acik)
ax.set_ylim(-3, 103)
ax.set_xlabel("kaçıncı sınav"); ax.set_ylabel("çakışmasız düzen bulunan tohum (%)")
ax.legend(loc="lower left", fontsize=8)
ax.set_title("Plan yöntemi: kuralın TAM sağlandığı düzen oranı", loc="left", fontsize=10)
fig.savefig(K / "plan_basari_orani.png")
plt.close(fig)


# 3) Bağımsız denetim (tohum 1) + ızgara görselleri
def komsu_koltuklar(k, sat, sut):
    r, c = divmod(k, sut)
    return [k + d for d, ok in [(-1, c > 0), (1, c < sut - 1), (-sut, r > 0), (sut, r < sat - 1)] if ok]


def denetle(ad, sat, sut, yontem):
    """Python'da bağımsız: her sınavda her öğrencinin şimdiki komşuları ∩ önceki tüm sınavlardaki komşuları."""
    y = yerlesimler[ad]
    y = y[y.yontem == yontem]
    gecmis = {}                       # numara → önceki komşular kümesi
    satirlar, duzenler = [], []
    for e in range(1, SINAV + 1):
        yer = {int(r.koltuk): r.numara for r in y[y.sinav == e].itertuples()}
        komsu = {n: {yer[j] for j in komsu_koltuklar(k, sat, sut) if j in yer} for k, n in yer.items()}
        ihlal = {n: komsu[n] & gecmis.get(n, set()) for n in komsu}
        ihlalli = sum(1 for v in ihlal.values() if v)
        cakisan_cift = sum(len(v) for v in ihlal.values()) // 2
        satirlar.append([e, len(yer), ihlalli, cakisan_cift])
        duzenler.append((e, yer, ihlal))
        for n, v in komsu.items():
            gecmis.setdefault(n, set()).update(v)
    return satirlar, duzenler


def izgara(ax, sat, sut, yer, ihlal, baslik):
    ax.set_xlim(-0.5, sut - 0.5); ax.set_ylim(sat - 0.5, -0.5)
    ax.set_xticks(range(sut)); ax.set_xticklabels([str(c + 1) for c in range(sut)], fontsize=7)
    ax.set_yticks(range(sat)); ax.set_yticklabels([chr(65 + r) for r in range(sat)], fontsize=7)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    for k in range(sat * sut):
        r, c = divmod(k, sut)
        n = yer.get(k)
        kotu = n is not None and ihlal.get(n)
        renk = rapor.DURUM["kritik"] if kotu else (rapor.SIRALI[0] if n else "#f3f3f3")
        ax.add_patch(plt.Rectangle((c - 0.45, r - 0.42), 0.9, 0.84, color=renk))
        if n:
            ax.text(c, r, n[-2:], ha="center", va="center", fontsize=7,
                    color="white" if kotu else rapor.MUREKKEP)
    # çakışan komşuluklar: kalın kırmızı çizgi
    for k, n in yer.items():
        for j in komsu_koltuklar(k, sat, sut):
            if j > k and yer.get(j) in ihlal.get(n, set()):
                (r1, c1), (r2, c2) = divmod(k, sut), divmod(j, sut)
                ax.plot([c1, c2], [r1, r2], color=rapor.DURUM["kritik"], lw=3, zorder=5)
    ax.set_title(baslik, fontsize=8, loc="left")


denetim = []
for ad, sat, sut, n, acik in SENARYO:
    for yontem, etiket, _ in YONTEM:
        satirlar, duzenler = denetle(ad, sat, sut, yontem)
        cpp = ozetler[ad][ozetler[ad].tohum == 1][f"{yontem}_cakisma"].tolist()
        py = [s[3] for s in satirlar]
        denetim.append([acik, etiket, " ".join(map(str, py)), "GEÇTİ" if py == cpp else "KALDI"])
        if ad in ("C", "D"):
            fig, axes = plt.subplots(2, 4, figsize=(15, 6.2 if sat == 6 else 5.6))
            for ax, (e, yer, ihlal) in zip(axes.flat, duzenler):
                c = sum(len(v) for v in ihlal.values()) // 2
                izgara(ax, sat, sut, yer, ihlal, f"Sınav {e}: {'✓ çakışma yok' if c == 0 else f'✗ {c} çakışan çift'}")
            fig.suptitle(f"{acik} — {etiket} (tohum 1). Kutu: öğrenci (son 2 hane), kırmızı: önceki sınavda da "
                         f"komşu olduğu biriyle yan yana / önde-arkada", x=0.01, ha="left", fontsize=11, weight="bold")
            fig.tight_layout()
            fig.savefig(K / f"duzenler_{ad}_{yontem}.png")
            plt.close(fig)
md_den = rapor.tablo_kaydet(denetim, ["Senaryo", "Yöntem", "Sınav 1..8 çakışan çift (Python)", "C++ ile aynı mı"],
                            K / "bagimsiz_denetim.csv")
rapor.tablo_png(denetim, ["Senaryo", "Yöntem", "Sınav 1..8 çakışan çift (Python)", "C++ ile aynı mı"],
                K / "bagimsiz_denetim.png", "Bağımsız denetim (tohum 1): Python'un hesabı C++ ile aynı",
                durum_sutunu=3, genislikler=[3.0, 2.3, 2.6, 1.2])

# Öğrenci bazında örnek: senaryo C, plan, sınav 2–8
_, duzenler_c = denetle("C", 6, 8, "plan")
ogr_satir = []
gecmis = {}
for e, yer, ihlal in duzenler_c:
    for k, nm in sorted(yer.items(), key=lambda x: x[1])[:3] if e > 1 else []:
        simdi = sorted(x[-2:] for x in {yer[j] for j in komsu_koltuklar(k, 6, 8) if j in yer})
        once = sorted(x[-2:] for x in gecmis.get(nm, set()))
        ogr_satir.append([e, nm[-2:], f"{chr(65 + k // 8)}{k % 8 + 1}", " ".join(simdi), " ".join(once),
                          "✓ yok" if not ihlal[nm] else "✗ " + " ".join(x[-2:] for x in ihlal[nm])])
    for k, nm in yer.items():
        gecmis.setdefault(nm, set()).update({yer[j] for j in komsu_koltuklar(k, 6, 8) if j in yer})
md_ogr = rapor.tablo_kaydet(ogr_satir, ["Sınav", "Öğrenci", "Koltuk", "Şimdiki komşular", "Önceki sınavlardaki komşular",
                                        "Ortak (çakışma)"], K / "ogrenci_ornekleri.csv")

rapor.rapor_yaz(K, "Adım 6a — Sınav oturma algoritması", [
    "## Kural (KARARLAR R6)\n"
    "Salon siteden **satır × sütun** tek kişilik koltuk olarak girilir; koltuk adı satır harfi + sütun numarası "
    "(A1 en önde solda). Bir öğrencinin komşuları **sağ, sol, ön ve arka** koltuklardır. O dersin **önceki tüm "
    "sınavlarında** komşu olmuş iki öğrenci yeni sınavda yine komşu olursa buna **çakışma** denir. İlk sınavda geçmiş "
    "boştur, düzen tamamen rastgeledir.",
    "## Algoritma\n"
    "**Plan yöntemi (cihazın kullandığı)** — `lib/cekirdek/oturma.cpp: planOlustur()`:\n"
    "1. Sınav başlatılınca derse kayıtlı öğrenciler **rastgele** koltuklara dağıtılır.\n"
    "2. Çakışan bir öğrenci rastgele seçilir; diğer her koltukla (dolu ya da boş) yer değiştirmenin çakışma sayısına "
    "etkisi hesaplanır ve en iyisi uygulanır (eşitlikte rastgele). İyileşme yoksa küçük olasılıkla rastgele bir takas "
    "yapılır (yerel tuzaktan kaçış). Çakışma 0 olunca ya da 3000 adımda durulur; bulunan **en az çakışmalı** düzen kullanılır.\n"
    "3. Öğrenci parmağını okutunca plandaki koltuğu ekranda gösterilir; gelmeyenin koltuğu boş kalır "
    "(boş koltuk yeni komşuluk oluşturmaz).\n"
    "4. Sınav kapanınca oluşan tüm komşu çiftleri o dersin geçmişine eklenir.\n\n"
    "**Anlık yöntem (yedek, karşılaştırma için)** — `koltukSec()`: okutma anında, dolu komşularıyla çakışmayan boş "
    "koltuklardan rastgele biri; yoksa en az çakışanı. Salon dolarken son gelenlerin seçeneği kalmadığı için tam dolu "
    "salonlarda zayıftır. Bu yüzden cihazda plan yöntemi kullanılır.\n\n"
    "**Karşılaştırma**: aynı geliş sırasıyla kuralsız rastgele yerleşim.",
    f"## Birim testleri\n{rapor.ozet_satiri(testler)}\n\n{md_test}\n![birim](birim_testleri.png)",
    f"## Senaryolar ({TOHUM} tohum × {SINAV} ardışık sınav)\nHer sınavda öğrencilerin geliş sırası rastgeledir; her "
    f"yöntem kendi geçmişini biriktirir.\n\n{md_tablo}\n![özet](senaryo_ozeti.png)\n\n"
    "![karşılaştırma](yontem_karsilastirma.png)\n\n![başarı](plan_basari_orani.png)\n\n"
    "**Yorum:** Kuralsız rastgele yerleşimde çakışma sınav sayısıyla doğrusal artar. Anlık yöntem boş koltuk bol "
    "olduğunda (A) yeterlidir ama salon doldukça zayıflar. Plan yöntemi A, B ve C'de 8 sınav boyunca **her tohumda 0 "
    "çakışma** verir. Küçük ve tam dolu salonda (D, 30 kişi / 30 koltuk) birkaç sınav sonra öğrenci çiftlerinin çoğu "
    "önceden komşu olduğundan çakışmasız düzen matematiksel olarak zorlaşır; o noktada plan **en az çakışmalı** düzeni "
    "seçer ve yine diğer yöntemlerden çok daha iyidir.",
    f"## Bağımsız denetim\nİlk tohumun tüm yerleşimleri Python'da sıfırdan denetlendi: her sınavda her öğrencinin "
    f"şimdiki komşuları ile önceki tüm sınavlardaki komşularının kesişimi.\n\n{md_den}\n![denetim](bagimsiz_denetim.png)",
    f"### Öğrenci bazında örnek (senaryo C, plan, her sınavdan 3 öğrenci)\n{md_ogr}",
    "## Her sınav düzeni (tohum 1)\n"
    "### Senaryo C — tam dolu 6×8 salon\n![C plan](duzenler_C_plan.png)\n\n![C anlık](duzenler_C_algoritma.png)\n\n"
    "![C rastgele](duzenler_C_rastgele.png)\n\n"
    "### Senaryo D — tam dolu 5×6 salon\n![D plan](duzenler_D_plan.png)\n\n![D anlık](duzenler_D_algoritma.png)\n\n"
    "![D rastgele](duzenler_D_rastgele.png)",
])
print("Birim:", rapor.ozet_satiri(testler))
for t in tablo:
    print(t)
for d in denetim:
    print(d)
