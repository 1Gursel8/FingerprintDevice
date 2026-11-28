"""Adım 2 — Kayıt Modu testi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim2_kayit.py
1) Birim testleri (test_02_kayit)
2) Sanal cihazda iki dersin sıralı kaydı (40 sentetik öğrenci; %15 kötü görüntü, %10 yanlış parmak, %5 gelmeyen)
3) Oluşan dosyaların 8 kontrolle doğrulanması + 20 farklı tohumla tekrar
Çıktılar: Testler/Çıktılar/2_KayitModu/
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
import rapor  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

K = rapor.cikti_klasoru("2_KayitModu")
VERI = Path(__file__).parent / "veri" / "sentetik_ogrenciler.csv"
DERS_ADLARI = {"BLM4021": "Gömülü Sistemler", "BLM3011": "Mikroişlemciler"}

# 1) Birim testleri
testler, _, ham = rapor.pio_test("test_02_kayit")
(K / "birim_test_cikti.txt").write_text(ham, encoding="utf-8")
md_test = rapor.tablo_kaydet(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.csv")
rapor.tablo_png(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.png",
                "Adım 2 — Kayıt Modu birim testleri", durum_sutunu=1, genislikler=[3.2, 1.0, 1.6])

rapor.sim_derle()
ogr = pd.read_csv(VERI, sep=";", dtype=str)


def oku(yol):
    return pd.read_csv(yol, sep=";", dtype=str, keep_default_na=False)


def deney_ve_kontrol(klasor, tohum):
    """Kayıt deneyini çalıştırır, oluşan dosyaları kontrol eder. Döner: (log, kontroller)"""
    if klasor.exists():
        shutil.rmtree(klasor)
    klasor.mkdir(parents=True)
    log = rapor.sim_deney("kayit", VERI, klasor, tohum)
    log["numara"] = log["numara"].astype(str)
    cihaz = klasor / "cihaz"
    dersler = oku(cihaz / "dersler.csv")
    sablonlar = oku(cihaz / "sablonlar.csv")
    sensor = oku(klasor / "sensor_sablonlari.csv")
    dosya = {k: oku(cihaz / k / "ogrenciler.csv") for k in DERS_ADLARI}
    k = []

    def kontrol(ad, kosul, ayrinti=""):
        k.append([ad, "GEÇTİ" if kosul else "KALDI", ayrinti])

    kontrol("C1 dersler.csv: 2 ders, doğru adlar",
            dict(zip(dersler.kod, dersler.ad)) == DERS_ADLARI, ", ".join(dersler.kod))
    beklenen = {kd: ogr[ogr.dersler.str.contains(kd)].numara.tolist() for kd in DERS_ADLARI}
    kontrol("C2 /<DERS>/ogrenciler.csv: öğrenciler aynı sırada",
            all(dosya[kd].numara.tolist() == beklenen[kd] for kd in DERS_ADLARI),
            " / ".join(f"{kd}: {len(dosya[kd])}" for kd in DERS_ADLARI))
    kaydedilen = log[log.sonuc == "KAYDEDILDI"]
    atlanan = log[log.sonuc == "ATLANDI"]
    ok3 = all(int(dosya[r.ders].set_index("numara").loc[r.numara, "sablon_id"]) > 0 for r in kaydedilen.itertuples())
    ok3 &= all(int(dosya[r.ders].set_index("numara").loc[r.numara, "sablon_id"]) == 0 for r in atlanan.itertuples())
    kontrol("C3 Kaydedilenin şablonu > 0, atlananın 0", ok3, f"{len(kaydedilen)} kayıt, {len(atlanan)} atlanan")
    kontrol("C4 sablonlar.csv: şablon no ve numara tekil",
            sablonlar.sablon_id.is_unique and sablonlar.numara.is_unique, f"{len(sablonlar)} şablon")
    ortak = [n for n in beklenen["BLM3011"] if n in beklenen["BLM4021"]]
    d1 = dosya["BLM4021"].set_index("numara").sablon_id
    d2 = dosya["BLM3011"].set_index("numara").sablon_id
    ok5 = all(d1[n] == d2[n] for n in ortak if d1[n] != "0")
    yeniden = sum(1 for n in ortak if d1[n] != "0")
    kontrol("C5 Ortak öğrenci iki derste aynı şablon (okutmasız)", ok5, f"{yeniden}/{len(ortak)} ortak öğrenci")
    sensor_map = dict(zip(sensor.sablon_id.astype(int), sensor.parmak.astype(int)))
    ok6 = all(sensor_map.get(int(r.sablon_id)) == int(r.numara) % 100000 for r in sablonlar.itertuples())
    kontrol("C6 Sensördeki şablon = doğru öğrencinin parmağı", ok6, "sensör tablosu ↔ sablonlar.csv")
    kontrol("C7 Sensör şablon sayısı = sablonlar.csv satır sayısı", len(sensor) == len(sablonlar),
            f"{len(sensor)} = {len(sablonlar)}")
    kontrol("C8 Yanlış parmak (uyuşmayan okutma) hiç kaydedilmedi", (sensor.parmak.astype(int) < 500000).all(),
            f"{int(log.hatali.sum())} hatalı okutma reddedildi")
    return log, k, dosya, sablonlar


# 2-3) Ana deney (tohum 42)
SIM = K / "simulasyon"
log, kontroller, dosya, sablonlar = deney_ve_kontrol(SIM, 42)
log.to_csv(K / "kayit_gunlugu.csv", index=False, sep=";", encoding="utf-8-sig")
md_kontrol = rapor.tablo_kaydet(kontroller, ["Kontrol", "Durum", "Ayrıntı"], K / "dosya_kontrolleri.csv")
rapor.tablo_png(kontroller, ["Kontrol", "Durum", "Ayrıntı"], K / "dosya_kontrolleri.png",
                "Adım 2 — oluşan dosyaların kontrolü (tohum 42)", durum_sutunu=1, genislikler=[4.2, 0.9, 2.6])

# Ders özeti
ozet = []
for kd in DERS_ADLARI:
    lg = log[log.ders == kd]
    toplam = len(dosya[kd])
    yeni = (lg.sonuc == "KAYDEDILDI").sum()
    ozet.append([f"{kd} {DERS_ADLARI[kd]}", toplam, yeni, toplam - len(lg), (lg.sonuc == "ATLANDI").sum(),
                 int(lg.okutma.sum()), int(lg.hatali.sum()),
                 f"{lg[lg.sonuc == 'KAYDEDILDI'].sure_ms.mean() / 1000:.1f}"])
bas_ozet = ["Ders", "Öğrenci", "Yeni kayıt", "Ortak (okutmasız)", "Atlanan", "Okutma", "Hatalı okutma",
            "Ort. süre/öğrenci (sn)"]
md_ozet = rapor.tablo_kaydet(ozet, bas_ozet, K / "ders_ozeti.csv")
rapor.tablo_png(ozet, bas_ozet, K / "ders_ozeti.png", "Adım 2 — ders bazında kayıt özeti",
                genislikler=[2.4, 0.8, 1.0, 1.4, 0.8, 0.8, 1.1, 1.6])

# Görsel: öğrenci × ders kayıt haritası
fig, ax = plt.subplots(figsize=(13, 2.6))
renk = {"yeni": rapor.KATEGORIK[0], "ortak": rapor.KATEGORIK[2], "atlandi": rapor.DURUM["kritik"],
        "yok": "#f1f1f1"}
for j, kd in enumerate(DERS_ADLARI):
    d = dosya[kd].set_index("numara")
    lg = log[log.ders == kd].set_index("numara")
    for i, n in enumerate(ogr.numara):
        if n not in d.index:
            durum, metin = "yok", ""
        elif d.loc[n, "sablon_id"] == "0":
            durum, metin = "atlandi", "✗"
        elif n in lg.index:
            durum, metin = "yeni", d.loc[n, "sablon_id"]
        else:
            durum, metin = "ortak", d.loc[n, "sablon_id"]
        ax.add_patch(plt.Rectangle((i, j), 0.92, 0.88, color=renk[durum]))
        ax.text(i + 0.46, j + 0.44, metin, ha="center", va="center", fontsize=6.5,
                color="white" if durum != "yok" else rapor.IKINCIL)
ax.set_xlim(0, len(ogr)); ax.set_ylim(0, 2); ax.invert_yaxis(); ax.grid(False)
ax.set_yticks([0.44, 1.44]); ax.set_yticklabels(list(DERS_ADLARI))
ax.set_xticks(np.arange(len(ogr)) + 0.46); ax.set_xticklabels([n[-2:] for n in ogr.numara], fontsize=7)
ax.set_xlabel("öğrenci (numaranın son iki hanesi)  —  kutudaki sayı: AS608 şablon numarası")
for s in ax.spines.values(): s.set_visible(False)
ax.legend(handles=[Patch(color=renk["yeni"], label="yeni kayıt (2 okutma)"),
                   Patch(color=renk["ortak"], label="ortak: başka dersin şablonu, okutmasız"),
                   Patch(color=renk["atlandi"], label="✗ atlandı (gelmedi)"),
                   Patch(color=renk["yok"], label="derste değil")],
          loc="upper center", bbox_to_anchor=(0.5, -0.45), ncol=4)
ax.set_title("Kayıt sonrası dosyalar: her öğrencinin her dersteki şablonu (ortaklar aynı numarayı paylaşır)",
             loc="left", fontsize=10)
fig.savefig(K / "kayit_haritasi.png")
plt.close(fig)

# Görsel: öğrenci başına okutma sayısı (yeni kayıtlar)
lg = log[log.sonuc == "KAYDEDILDI"]
sayi = lg.okutma.value_counts().sort_index()
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.bar(sayi.index.astype(str), sayi.values, color=rapor.KATEGORIK[0], width=0.55)
for x, v in zip(sayi.index.astype(str), sayi.values):
    ax.text(x, v + 0.3, str(v), ha="center", fontsize=9, color=rapor.MUREKKEP)
ax.set_xlabel("bir öğrencinin kaydı için gereken okutma sayısı (en az 2)")
ax.set_ylabel("öğrenci sayısı")
ax.set_title("Okutma sayısı dağılımı — fazlası kötü görüntü / uyuşmayan okutmadan", loc="left", fontsize=10)
fig.savefig(K / "okutma_sayisi.png")
plt.close(fig)

# Çok tohumlu tekrar
tekrar = []
for tohum in range(1, 21):
    lg2, k2, _, sb2 = deney_ve_kontrol(K / "_tmp", tohum)
    tekrar.append([tohum, sum(1 for x in k2 if x[1] == "GEÇTİ"), len(k2), (lg2.sonuc == "KAYDEDILDI").sum(),
                   (lg2.sonuc == "ATLANDI").sum(), int(lg2.hatali.sum()), len(sb2)])
shutil.rmtree(K / "_tmp")
tekrar_df = pd.DataFrame(tekrar, columns=["tohum", "gecen", "kontrol", "kayit", "atlanan", "hatali", "sablon"])
tekrar_df.to_csv(K / "tohum_tekrari.csv", index=False, sep=";", encoding="utf-8-sig")
tum_gecti = (tekrar_df.gecen == tekrar_df.kontrol).all()

# Dosya önizlemeleri
agac = "\n".join(f"{p.relative_to(SIM / 'cihaz')}" for p in sorted((SIM / "cihaz").rglob("*")) if p.is_file())
onizleme = (SIM / "cihaz" / "BLM3011" / "ogrenciler.csv").read_text(encoding="utf-8").splitlines()[:14]
ekran = (SIM / "ekran_gunlugu.txt").read_text(encoding="utf-8").splitlines()[:9]

rapor.rapor_yaz(K, "Adım 2 — Kayıt Modu", [
    "## Ne yapıldı\n"
    "- `lib/cekirdek/veri.{h,cpp}`: dosya biçimleri. `/dersler.csv` (kod;ad), **ders koduyla klasör** "
    "`/<DERS>/ogrenciler.csv` (sablon_id;numara;ad;soyad; 0 = henüz kayıtsız), `/sablonlar.csv` (sensördeki her şablonun "
    "sahibi). Ders kodu verilmezse ders adından üretilir (\"Gömülü Sistemler\" → `GOMULUSISTEMLER`).\n"
    "- `lib/cekirdek/kayit_modu.{h,cpp}`: dersin listesini **sırayla** dolaşır. Her öğrenci: okutma 1 (parmak başka "
    "öğrenciye kayıtlı mı diye sensörde aranır) → kaldır → okutma 2 → RegModel → ilk boş şablon numarasına Store → "
    "**önce dosyalar yazılır, sonra** \"KAYDEDİLDİ\". Uyuşmazlıkta aynı öğrenci baştan. Başka derste şablonu olan öğrenci "
    "okutma yapmadan aynı şablonu alır. Atla / bitir komutları; yeniden başlatınca ilk kayıtsız öğrenciden devam eder.\n"
    "- `lib/cekirdek/cihaz.{h,cpp}`: modları yöneten sınıf (BEKLEME, KAYIT; sonraki adımlarda DERS, SINAV), ekran "
    "zamanlaması, olay günlüğü, JSON komutları: `ders_ekle`, `kayit_baslat`, `kayit_atla`, `kayit_bitir`.\n"
    "- Sanal cihaz: `DiskDepo` (cihaz dosyalarını Mac'te bir klasöre yazar), sentetik veri "
    "(`Testler/veri/sentetik_ogrenciler.csv`: 40 öğrenci, BLM4021: 1–30, BLM3011: 21–40).",
    f"## Birim testleri\n{rapor.ozet_satiri(testler)}\n\n{md_test}\n![birim](birim_testleri.png)",
    "## Simülasyon: iki dersin sıralı kaydı\n%15 kötü görüntü, %10 ikinci okutmada başka parmak, %5 gelmeyen öğrenci "
    "(atlanır). Önce BLM4021 (30 öğrenci), sonra BLM3011 (20 öğrenci; 10'u ortak).\n\n"
    f"{md_ozet}\n![özet](ders_ozeti.png)\n\n![harita](kayit_haritasi.png)\n\n![okutma](okutma_sayisi.png)",
    f"## Oluşan dosyaların kontrolü\n{md_kontrol}\n![kontroller](dosya_kontrolleri.png)\n\n"
    f"**20 farklı tohumla tekrar:** {'tüm çalıştırmalarda 8/8 kontrol geçti' if tum_gecti else 'KALAN VAR — tohum_tekrari.csv'} "
    f"(kayıt: {tekrar_df.kayit.min()}–{tekrar_df.kayit.max()}, atlanan: {tekrar_df.atlanan.min()}–{tekrar_df.atlanan.max()}, "
    f"reddedilen hatalı okutma: {tekrar_df.hatali.min()}–{tekrar_df.hatali.max()}).",
    f"### Cihazdaki dosya ağacı (`simulasyon/cihaz/`)\n```\n{agac}\n```\n"
    f"### `BLM3011/ogrenciler.csv` (ilk satırlar)\n```\n" + "\n".join(onizleme) + "\n```\n"
    f"### Ekran günlüğü (ilk öğrenciler)\n```\n" + "\n".join(ekran) + "\n```",
])
print("Birim:", rapor.ozet_satiri(testler))
print("Kontroller:", sum(1 for x in kontroller if x[1] == "GEÇTİ"), "/", len(kontroller), "| 20 tohum hepsi:", tum_gecti)
for s in ozet:
    print(s)
