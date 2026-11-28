"""Adım 3 — Hafızadaki parmak izleriyle karşılaştırma testi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim3_karsilastirma.py
1) Birim testleri (test_03_tanima)
2) Uçtan uca sanal cihaz: BLM4021'in 30 öğrencisi Kayıt Modu ile kaydedilir; 40 öğrencinin her biri
   bekleme modunda 5 kez okutulur (31–40 kayıtsız), gürültüsüz → karşılaştırma doğruluğu
Çıktılar: Testler/Çıktılar/3_Karsilastirma/
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
import rapor  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

K = rapor.cikti_klasoru("3_Karsilastirma")
VERI = Path(__file__).parent / "veri" / "sentetik_ogrenciler.csv"
TEKRAR = 5

testler, _, ham = rapor.pio_test("test_03_tanima")
(K / "birim_test_cikti.txt").write_text(ham, encoding="utf-8")
md_test = rapor.tablo_kaydet(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.csv")
rapor.tablo_png(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.png",
                "Adım 3 — karşılaştırma birim testleri", durum_sutunu=1, genislikler=[3.2, 1.0, 1.6])

rapor.sim_derle()
df = rapor.sim_deney("tanima", VERI, TEKRAR, 0, 0, 0, 42, metin=("okutulan", "bulunan", "ekran2"))
df.to_csv(K / "tanima_okutmalari.csv", index=False, sep=";", encoding="utf-8-sig")

kayitli = df[df.kayitli == 1]
kayitsiz = df[df.kayitli == 0]
dogru = ((kayitli.sonuc == "TANINDI") & (kayitli.bulunan == kayitli.okutulan)).sum()
yanlis_kisi = ((kayitli.sonuc == "TANINDI") & (kayitli.bulunan != kayitli.okutulan)).sum()
dogru_red = (kayitsiz.sonuc == "TANINMADI").sum()
yanlis_kabul = (kayitsiz.sonuc == "TANINDI").sum()
ozet = [
    ["Kayıtlı öğrenci okutması", len(kayitli), f"{dogru} doğru kişi", f"%{100 * dogru / len(kayitli):.1f}",
     "GEÇTİ" if dogru == len(kayitli) else "KALDI"],
    ["Kayıtlı → yanlış kişi", len(kayitli), str(yanlis_kisi), f"%{100 * yanlis_kisi / len(kayitli):.1f}",
     "GEÇTİ" if yanlis_kisi == 0 else "KALDI"],
    ["Kayıtsız öğrenci okutması", len(kayitsiz), f"{dogru_red} 'Eşleşme yok'", f"%{100 * dogru_red / len(kayitsiz):.1f}",
     "GEÇTİ" if dogru_red == len(kayitsiz) else "KALDI"],
    ["Kayıtsız → yanlış kabul", len(kayitsiz), str(yanlis_kabul), f"%{100 * yanlis_kabul / len(kayitsiz):.1f}",
     "GEÇTİ" if yanlis_kabul == 0 else "KALDI"],
    ["Ekran: tanınan → ad soyad + numara", (kayitli.sonuc == "TANINDI").sum(),
     str(((kayitli.ekran2 == kayitli.okutulan) & (kayitli.ekran3 == "EŞLEŞME VAR")).sum()), "",
     "GEÇTİ" if ((kayitli.ekran2 == kayitli.okutulan)).all() else "KALDI"],
    ["Parmak → ekran gecikmesi (sanal)", len(df), f"ort {df.gecikme_ms.mean():.0f} ms",
     f"en çok {df.gecikme_ms.max()} ms", "GEÇTİ" if df.gecikme_ms.max() < 1500 else "KALDI"],
]
bas = ["Ölçüt", "Okutma", "Sonuç", "Oran", "Durum"]
md_ozet = rapor.tablo_kaydet(ozet, bas, K / "dogruluk_ozeti.csv")
rapor.tablo_png(ozet, bas, K / "dogruluk_ozeti.png", f"Adım 3 — karşılaştırma doğruluğu ({len(df)} okutma, gürültüsüz)",
                durum_sutunu=4, genislikler=[3.0, 0.8, 1.6, 1.2, 0.9])

# Karışıklık matrisi: okutulan öğrenci (satır) × bulunan şablon sahibi (sütun) + "Eşleşme yok"
ogrenciler = sorted(df.okutulan.unique())
sutunlar = sorted([n for n in df.bulunan.unique() if n]) + ["yok"]
M = np.zeros((len(ogrenciler), len(sutunlar)), dtype=int)
for r in df.itertuples():
    j = sutunlar.index(r.bulunan) if r.bulunan else len(sutunlar) - 1
    M[ogrenciler.index(r.okutulan), j] += 1
fig, ax = plt.subplots(figsize=(10, 9))
cmap = ListedColormap(["#ffffff", rapor.SIRALI[0], rapor.SIRALI[1], rapor.SIRALI[2], rapor.SIRALI[3]])
ax.imshow(np.minimum(M, 5), cmap=cmap, vmin=0, vmax=5, aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        if M[i, j]:
            ax.text(j, i, M[i, j], ha="center", va="center", fontsize=6.5, color="white")
ax.set_xticks(range(len(sutunlar))); ax.set_xticklabels([s[-2:] if s != "yok" else "yok" for s in sutunlar],
                                                        fontsize=7)
ax.set_yticks(range(len(ogrenciler))); ax.set_yticklabels([s[-2:] for s in ogrenciler], fontsize=7)
ax.set_xlabel("sensörün bulduğu şablonun sahibi (numaranın son iki hanesi; yok = eşleşme yok)")
ax.set_ylabel("okutulan öğrenci (31–40 kayıtsız)")
ax.grid(False)
ax.axhline(29.5, color=rapor.DURUM["kritik"], lw=1.2, ls="--")
ax.text(0, 31.5, "kayıtlı ↑ / kayıtsız ↓", ha="left", va="bottom", fontsize=8, color=rapor.IKINCIL)
ax.set_title(f"Karşılaştırma matrisi — {TEKRAR} okutma/öğrenci: köşegen = doğru kişi, son sütun = eşleşme yok",
             loc="left", fontsize=10)
fig.savefig(K / "karsilastirma_matrisi.png")
plt.close(fig)

# Gecikme histogramı
fig, ax = plt.subplots(figsize=(7.5, 3.4))
ax.hist(df.gecikme_ms, bins=range(400, 700, 20), color=rapor.KATEGORIK[0], edgecolor="white", linewidth=2)
ax.set_xlabel("parmak konmasından ekranda sonuç görünmesine (sanal ms)")
ax.set_ylabel("okutma sayısı")
ax.set_title("Karşılaştırma gecikmesi: yoklama ≤100 + GenImg 200 + Img2Tz 100 + Search 150 ms", loc="left",
             fontsize=10)
fig.savefig(K / "gecikme.png")
plt.close(fig)

ornek = df.head(8)[["okutulan", "sonuc", "bulunan", "sablon", "skor", "ekran1", "ekran3", "renk", "gecikme_ms"]]
md_ornek = rapor.tablo_kaydet(ornek.values.tolist(), list(ornek.columns), K / "ornek_okutmalar.csv")

rapor.rapor_yaz(K, "Adım 3 — Hafızadaki parmak izleriyle karşılaştırma", [
    "## Ne yapıldı\n"
    "- `lib/cekirdek/tanima.{h,cpp}`: `tani()` — AS608'e **Search** komutu: tampon 1'deki parmak, sensörün belleğindeki "
    "**tüm şablonlarla** karşılaştırılır; dönen şablon numarası `/sablonlar.csv` ile öğrenciye çevrilir. Sonuçlar: "
    "TANINDI, TANINMADI, SAHIPSIZ_SABLON (sensörde var ama tabloda yok), SENSOR_HATASI. `derseKayitli()` ders listesi kontrolü.\n"
    "- `Cihaz` bekleme modu: okutma → karşılaştırma → olay günlüğüne `TANIMA` olayı (şablon no, skor) → ekran mesajı.\n"
    "- Sanal cihaz: `deney tanima` — kayıt + toplu okutma; gürültü parametreleri Adım 4'te kullanılacak.",
    f"## Birim testleri\n{rapor.ozet_satiri(testler)}\n\n{md_test}\n![birim](birim_testleri.png)",
    f"## Uçtan uca karşılaştırma (gürültüsüz)\nBLM4021'in 30 öğrencisi Kayıt Modu ile kaydedildi; 40 öğrencinin her biri "
    f"{TEKRAR} kez, rastgele sırayla okutuldu.\n\n{md_ozet}\n![özet](dogruluk_ozeti.png)\n\n"
    "![matris](karsilastirma_matrisi.png)\n\n![gecikme](gecikme.png)",
    f"### Örnek okutmalar\n{md_ornek}",
])
print("Birim:", rapor.ozet_satiri(testler))
for s in ozet:
    print(s)
