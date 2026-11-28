"""Adım 4 — Karşılaştırmanın sentetik verilerle sınanması + ekran / LED / buzzer geri bildirimi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim4_geri_bildirim.py
1) Birim testleri (test_04_geri_bildirim)
2) 4 gürültü seviyesi × 400 okutma (30 kayıtlı + 10 kayıtsız öğrenci, her biri 10 kez):
   tanıma doğruluğu, ölçülen FRR/FAR, her okutmada geri bildirimin (ekran, LED, buzzer) doğruluğu
3) LED/buzzer zaman çizelgesi ve OLED ekran görüntüleri
Çıktılar: Testler/Çıktılar/4_GeriBildirim/
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
import rapor  # noqa: E402
import oled  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

K = rapor.cikti_klasoru("4_GeriBildirim")
VERI = Path(__file__).parent / "veri" / "sentetik_ogrenciler.csv"
ad_soyad = {r.numara: f"{r.ad} {r.soyad}" for r in pd.read_csv(VERI, sep=";", dtype=str).itertuples()}

# 1) Birim testleri
testler, _, ham = rapor.pio_test("test_04_geri_bildirim")
(K / "birim_test_cikti.txt").write_text(ham, encoding="utf-8")
md_test = rapor.tablo_kaydet(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.csv")
rapor.tablo_png(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.png",
                "Adım 4 — geri bildirim birim testleri", durum_sutunu=1, genislikler=[3.2, 1.0, 1.6])

# 2) Gürültü seviyeleri
rapor.sim_derle()
SEVIYELER = [("Gürültüsüz", 0, 0, 0), ("Düşük", 0.05, 0.01, 0.005), ("Orta", 0.15, 0.03, 0.01),
             ("Yüksek", 0.30, 0.08, 0.03)]


def beklenen_geri_bildirim(r):
    """Okutma sonucuna göre olması gereken (renk, led, bip, 1. satır)."""
    if r.sonuc == "TANINDI":
        return ("YESIL", "SABIT", "SESSIZ", ad_soyad.get(r.bulunan, "?"))
    if r.sonuc == "TANINMADI":
        return ("KIRMIZI", "YANIP_SONME", "ALARM", "EŞLEŞME YOK")
    return ("SARI", "SABIT", "IKI_KISA", "Görüntü alınamadı")   # 3 kötü görüntü


tum = []
ozet, tutarlilik = [], []
for ad, kotu, frr, far in SEVIYELER:
    df = rapor.sim_deney("tanima", VERI, 10, kotu, frr, far, 42, metin=("okutulan", "bulunan", "ekran2"))
    df["seviye"] = ad
    tum.append(df)
    k, u = df[df.kayitli == 1], df[df.kayitli == 0]
    dogru = ((k.sonuc == "TANINDI") & (k.bulunan == k.okutulan)).mean()
    yanlis_red = (k.sonuc == "TANINMADI").mean()
    yanlis_kisi = ((k.sonuc == "TANINDI") & (k.bulunan != k.okutulan)).mean()
    okunamadi = (df.sonuc == "OKUNAMADI").mean()
    dogru_red = (u.sonuc == "TANINMADI").mean()
    yanlis_kabul = (u.sonuc == "TANINDI").mean()
    ozet.append([ad, f"%{kotu * 100:g} / %{frr * 100:g} / %{far * 100:g}", len(df), f"%{100 * dogru:.1f}",
                 f"%{100 * yanlis_red:.1f}", f"%{100 * yanlis_kisi:.1f}", f"%{100 * dogru_red:.1f}",
                 f"%{100 * yanlis_kabul:.1f}", f"%{100 * okunamadi:.1f}"])
    # geri bildirim: her okutmada gözlenen = beklenen mi?
    uyan = 0
    for r in df.itertuples():
        b = beklenen_geri_bildirim(r)
        if (r.renk, r.led, r.bip, r.ekran1) == b and (r.sonuc != "TANINDI" or r.ekran2 == r.bulunan):
            uyan += 1
    tutarlilik.append([ad, len(df), uyan, f"%{100 * uyan / len(df):.1f}", "GEÇTİ" if uyan == len(df) else "KALDI"])

df_tum = pd.concat(tum)
df_tum.to_csv(K / "okutmalar_tum_seviyeler.csv", index=False, sep=";", encoding="utf-8-sig")
bas_ozet = ["Gürültü", "Kötü gör. / FRR / FAR", "Okutma", "Doğru kişi (kayıtlı)", "Yanlış red", "Yanlış kişi",
            "Doğru red (kayıtsız)", "Yanlış kabul", "Okunamadı"]
md_ozet = rapor.tablo_kaydet(ozet, bas_ozet, K / "tanima_ozeti.csv")
rapor.tablo_png(ozet, bas_ozet, K / "tanima_ozeti.png", "Adım 4 — gürültü seviyelerine göre karşılaştırma sonuçları",
                genislikler=[1.1, 1.7, 0.7, 1.4, 1.0, 1.0, 1.4, 1.1, 1.0])
bas_t = ["Gürültü", "Okutma", "Geri bildirimi doğru", "Oran", "Durum"]
md_t = rapor.tablo_kaydet(tutarlilik, bas_t, K / "geri_bildirim_dogrulugu.csv")
rapor.tablo_png(tutarlilik, bas_t, K / "geri_bildirim_dogrulugu.png",
                "Adım 4 — her okutmada ekran + LED + buzzer doğru mu?", durum_sutunu=4,
                genislikler=[1.2, 0.8, 1.6, 0.8, 0.9])

kural = [["Eşleşme var", "Ad Soyad / Numara / EŞLEŞME VAR / saat", "Yeşil, sabit", "Sessiz", "2,5 sn"],
         ["Eşleşme yok", "EŞLEŞME YOK / Parmak izi / tanınmadı / saat", "Kırmızı, 250 ms yanıp söner",
          "Alarm: 200 ms öt / 200 ms sus", "2,5 sn"],
         ["Görüntü alınamadı (3 deneme)", "Görüntü alınamadı / tekrar okutun", "Sarı, sabit", "İki kısa bip", "1,5 sn"],
         ["Bekleme", "HAZIR / mod / Parmak okutun / saat", "Sönük mavi", "Sessiz", "süresiz"]]
md_kural = rapor.tablo_kaydet(kural, ["Durum", "Ekran", "LED", "Buzzer", "Süre"], K / "geri_bildirim_kurallari.csv")

# Grafik: sonuç payları (kayıtlı / kayıtsız), durum renkleri
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
etik = [s[0] for s in SEVIYELER]
for ax, (baslik, alt, dilimler) in zip(axes, [
    ("Kayıtlı öğrenci okutmaları", 1, [("doğru kişi", rapor.DURUM["iyi"], lambda d: (d.sonuc == "TANINDI") & (d.bulunan == d.okutulan)),
                                       ("okunamadı", rapor.DURUM["uyari"], lambda d: d.sonuc == "OKUNAMADI"),
                                       ("yanlış red", rapor.DURUM["ciddi"], lambda d: d.sonuc == "TANINMADI"),
                                       ("yanlış kişi", rapor.DURUM["kritik"], lambda d: (d.sonuc == "TANINDI") & (d.bulunan != d.okutulan))]),
    ("Kayıtsız öğrenci okutmaları", 0, [("doğru red", rapor.DURUM["iyi"], lambda d: d.sonuc == "TANINMADI"),
                                        ("okunamadı", rapor.DURUM["uyari"], lambda d: d.sonuc == "OKUNAMADI"),
                                        ("yanlış kabul", rapor.DURUM["kritik"], lambda d: d.sonuc == "TANINDI")])]):
    taban = np.zeros(len(etik))
    for ad, renk, f in dilimler:
        v = np.array([100 * f(df_tum[(df_tum.seviye == s) & (df_tum.kayitli == alt)]).mean() for s in etik])
        ax.bar(etik, v, bottom=taban, color=renk, label=ad, width=0.55, edgecolor="white", linewidth=2)
        taban += v
    ilk = np.array([100 * dilimler[0][2](df_tum[(df_tum.seviye == s) & (df_tum.kayitli == alt)]).mean() for s in etik])
    for i, v in enumerate(ilk):
        ax.text(i, v / 2, f"%{v:.1f}", ha="center", va="center", color="white", fontsize=9, weight="bold")
    ax.set_title(baslik, loc="left", fontsize=10)
    ax.set_ylim(0, 100)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=4, fontsize=8)
axes[0].set_ylabel("okutmaların yüzdesi")
fig.suptitle("Gürültü arttıkça hatalar sensör kaynaklı artar; sistem her sonucu doğru geri bildirimle gösterir",
             x=0.01, ha="left", fontsize=11, weight="bold")
fig.savefig(K / "tanima_sonuclari.png")
plt.close(fig)

# 3) LED / buzzer zaman çizelgesi
ds = rapor.sim_deney("desen")
mesajlar = list(dict.fromkeys(ds.mesaj))
fig, axes = plt.subplots(len(mesajlar), 1, figsize=(10, 1.25 * len(mesajlar) + 0.6), sharex=True)
for ax, m in zip(axes, mesajlar):
    d = ds[ds.mesaj == m]
    renkler = [(r / 255, g / 255, b / 255) for r, g, b in zip(d.r, d.g, d.b)]
    for t, c in zip(d.t_ms, renkler):
        if c != (0, 0, 0):
            ax.add_patch(plt.Rectangle((t, 0.55), 10, 0.4, color=c, lw=0))
    ax.fill_between(d.t_ms, 0.05, 0.05 + 0.4 * d.buzzer, step="post", color=rapor.MUREKKEP, lw=0)
    ax.set_ylim(0, 1); ax.set_yticks([0.25, 0.75]); ax.set_yticklabels(["buzzer", "LED"], fontsize=8)
    ax.grid(False)
    ax.set_title(m, loc="left", fontsize=9)
axes[-1].set_xlabel("mesaj başladıktan sonra geçen süre (ms) — süre dolunca bekleme ekranına (sönük mavi) dönülür")
fig.suptitle("LED ve buzzer desenleri (desenDurumu, ESP32'de pinlere aynen uygulanır)", x=0.01, ha="left",
             fontsize=11, weight="bold")
fig.tight_layout()
fig.savefig(K / "led_buzzer_cizelgesi.png")
plt.close(fig)

# OLED ekran görüntüleri
ornek_ok = df_tum[(df_tum.sonuc == "TANINDI")].iloc[0]
ekranlar = [
    ("ekran_eslesme_var.png", [ornek_ok.ekran1, ornek_ok.ekran2, ornek_ok.ekran3, "13:05"], "YESIL", "",
     "Eşleşme var"),
    ("ekran_eslesme_yok.png", ["EŞLEŞME YOK", "Parmak izi", "tanınmadı", "13:05"], "KIRMIZI", "ALARM",
     "Eşleşme yok (LED yanıp söner)"),
    ("ekran_goruntu_alinamadi.png", ["Görüntü alınamadı", "Parmağı kaldırıp", "tekrar okutun", ""], "SARI",
     "iki kısa", "Kötü görüntü"),
    ("ekran_bekleme.png", ["HAZIR", "Mod: bekleme", "Parmak okutun", "13:05"], "SONUK_MAVI", "", "Bekleme"),
]
for dosya, satir, led, bip, baslik in ekranlar:
    oled.ekran(satir, K / dosya, led=led, bip=bip, baslik=baslik)
oled.ekranlar_yan_yana([K / e[0] for e in ekranlar], K / "ekranlar.png")

rapor.rapor_yaz(K, "Adım 4 — Sentetik verilerle sınama, ekran, LED ve buzzer", [
    "## Ne yapıldı\n"
    "- `lib/cekirdek/desen.{h,cpp}`: LED ve buzzer zaman desenleri (`desenDurumu`), UTF-8 güvenli isim kısaltma.\n"
    "- `src/donanim/oled_geri_bildirim.{h,cpp}`: SSD1306 OLED (U8g2, Türkçe `_te` font), RGB LED (LEDC PWM), buzzer; "
    "her loop() turunda desen pinlere uygulanır (bloklamaz, `delay()` yok).\n"
    "- `src/donanim/saat_rtc.{h,cpp}`: DS3231 saat (yoksa yedek saat); `saat_ayarla` komutu.\n"
    "- Butonlar: BTN1 cihaz bilgisi, BTN2 kayıtta öğrenciyi atla. `main.cpp` Adım 4 sürümü.\n"
    "- Eşleşmede buzzer **sessiz** (yalnız yeşil LED), eşleşme yokken **kırmızı LED yanıp söner + buzzer öter** (KARARLAR R3).",
    f"## Geri bildirim kuralları\n{md_kural}",
    "![ekranlar](ekranlar.png)\n\n![desen](led_buzzer_cizelgesi.png)",
    f"## Birim testleri\n{rapor.ozet_satiri(testler)}\n\n{md_test}\n![birim](birim_testleri.png)",
    "## Sentetik verilerle sınama\n30 kayıtlı (Kayıt Modu ile) + 10 kayıtsız öğrenci, her biri 10 kez, rastgele sırayla "
    "okutuldu (seviye başına 400 okutma). Gürültü: kötü görüntü (her deneme), FRR (kayıtlı parmağın bulunamaması), "
    "FAR (kayıtsız parmağın rastgele bir şablonla eşleşmesi).\n\n"
    f"{md_ozet}\n![özet](tanima_ozeti.png)\n\n![sonuçlar](tanima_sonuclari.png)\n\n"
    "**Yorum:** Gürültüsüzde sonuç %100 doğrudur. Gürültü arttıkça ölçülen yanlış red / yanlış kabul oranları ayarlanan "
    "sensör hata oranlarını izler: hatalar sistemden değil sensörden gelir. Gerçek AS608'in oranları Adım 10'da ölçülecek.",
    f"### Geri bildirim doğruluğu\nHer okutmada ekran satırı, LED rengi, LED deseni ve buzzer deseni sonuca göre "
    f"beklenenle karşılaştırıldı.\n\n{md_t}\n![tutarlılık](geri_bildirim_dogrulugu.png)",
])
print("Birim:", rapor.ozet_satiri(testler))
for s in ozet:
    print(s)
for s in tutarlilik:
    print(s)
