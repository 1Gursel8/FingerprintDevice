"""rapor.py — adım test betiklerinin ortak yardımcıları.

- pio_test(): PlatformIO native birim testlerini çalıştırır, sonuçları tabloya çevirir.
- tablo_kaydet(): tabloyu CSV (Excel uyumlu, UTF-8 BOM) olarak kaydeder, Markdown döndürür.
- tablo_png(): tabloyu PNG görsele çevirir (durum sütunu renkli).
- rapor_yaz(): adımın RAPOR.md dosyasını yazar.
Renkler dataviz referans paletinden: kategorik sıra sabit, durum renkleri yalnız durum için.
"""
import csv
import re
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

KOK = Path(__file__).resolve().parents[2]
FIRMWARE = KOK / "Kodlar" / "firmware"
CIKTILAR = KOK / "Testler" / "Çıktılar"
PIO = "pio"

# Kategorik (sabit sıra) ve durum renkleri
KATEGORIK = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
DURUM = {"iyi": "#0aac23", "uyari": "#fbb315", "ciddi": "#f18a59", "kritik": "#dc3c3d"}
MUREKKEP = "#191919"
IKINCIL = "#666666"
IZGARA = "#e7e7e7"
EKSEN = "#c2c2c2"
SIRALI = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be"]


def stil():
    """Tüm grafikler için ortak, sade matplotlib stili."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.edgecolor": EKSEN, "axes.labelcolor": IKINCIL, "axes.titlecolor": MUREKKEP,
        "axes.titlesize": 12, "axes.titleweight": "bold",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": IZGARA, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "xtick.color": IKINCIL, "ytick.color": IKINCIL, "legend.frameon": False,
        "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
    })


stil()


def cikti_klasoru(ad):
    """Testler/Çıktılar/<ad>/ klasörünü oluşturup döndürür."""
    k = CIKTILAR / ad
    k.mkdir(parents=True, exist_ok=True)
    return k


_SATIR = re.compile(r"^(?P<dosya>.*?):(?P<satir>\d+): (?P<ad>\w+)(?P<ileti>.*?)\s*\[(?P<durum>PASSED|FAILED|IGNORED)\]")


def pio_test(filtre):
    """`pio test -e native -f <filtre>` çalıştırır. Döner: (satırlar, geçti_mi, ham_çıktı).
    satırlar: [test_adı, durum, ileti]"""
    p = subprocess.run([PIO, "test", "-e", "native", "-f", filtre], cwd=FIRMWARE,
                       capture_output=True, text=True)
    cikti = (p.stdout + p.stderr).replace(f"{KOK}/", "")   # yerel klasör yolu rapora yazılmasın
    satirlar = []
    for s in cikti.splitlines():
        m = _SATIR.match(s.strip())
        if m:
            durum = {"PASSED": "GEÇTİ", "FAILED": "KALDI", "IGNORED": "ATLANDI"}[m["durum"]]
            satirlar.append([m["ad"], durum, m["ileti"].strip(" :\t")])
    return satirlar, p.returncode == 0, cikti


def pio_run(ortam):
    """`pio run -e <ortam>` çalıştırır. Döner: (başarılı_mı, ram_yüzde, flash_yüzde, ham_çıktı)."""
    p = subprocess.run([PIO, "run", "-e", ortam], cwd=FIRMWARE, capture_output=True, text=True)
    cikti = p.stdout + p.stderr
    ram = re.search(r"RAM:\s+\[.*?\]\s+([\d.]+)%", cikti)
    flash = re.search(r"Flash:\s+\[.*?\]\s+([\d.]+)%", cikti)
    return (p.returncode == 0, float(ram[1]) if ram else None, float(flash[1]) if flash else None, cikti)


def tablo_kaydet(satirlar, basliklar, yol):
    """CSV'ye (UTF-8 BOM, ';' — Excel Türkçe uyumlu) yazar; Markdown tablo metni döndürür."""
    yol = Path(yol)
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(basliklar)
        w.writerows(satirlar)
    md = "| " + " | ".join(basliklar) + " |\n|" + "---|" * len(basliklar) + "\n"
    for s in satirlar:
        md += "| " + " | ".join(str(x).replace("|", "/") for x in s) + " |\n"
    return md


def tablo_png(satirlar, basliklar, yol, baslik, durum_sutunu=None, genislikler=None):
    """Tabloyu PNG olarak çizer. durum_sutunu verilirse GEÇTİ/KALDI hücreleri renklenir (etiketle birlikte)."""
    n = len(satirlar)
    fig_h = 0.55 + 0.25 * (n + 1)
    fig_w = 2.0 + 1.6 * len(basliklar) if not genislikler else sum(genislikler) + 0.6
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    ax.axis("off")
    t = ax.table(cellText=[[str(x) for x in s] for s in satirlar], colLabels=basliklar, loc="upper center",
                 cellLoc="left", colLoc="left", colWidths=None if not genislikler else
                 [g / sum(genislikler) for g in genislikler])
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    t.scale(1, 1.35)
    for (r, c), hucre in t.get_celld().items():
        hucre.set_edgecolor(IZGARA)
        if r == 0:
            hucre.set_text_props(weight="bold", color=MUREKKEP)
            hucre.set_facecolor("#f4f4f4")
        elif durum_sutunu is not None and c == durum_sutunu:
            v = hucre.get_text().get_text()
            if v.startswith("GEÇTİ") or v.startswith("✓"):
                hucre.set_facecolor("#e3f6e6")
            elif v.startswith("KALDI") or v.startswith("✗"):
                hucre.set_facecolor("#fbe2e2")
    ax.set_title(baslik, loc="left", pad=6)
    fig.savefig(yol)
    plt.close(fig)


def rapor_yaz(klasor, baslik, bolumler):
    """klasor/RAPOR.md dosyasını yazar. bolumler: Markdown metin parçaları listesi."""
    metin = f"# {baslik}\n\n" + "\n\n".join(bolumler) + "\n"
    (Path(klasor) / "RAPOR.md").write_text(metin, encoding="utf-8")


def ozet_satiri(satirlar):
    """Test satırlarından 'x/y geçti' özet metni."""
    gecen = sum(1 for s in satirlar if s[1] == "GEÇTİ")
    return f"**{gecen}/{len(satirlar)} test geçti**"


def sim_derle():
    """Sanal cihazı (pio run -e sim) derler; başarısızsa hata verir."""
    basarili, _, _, cikti = pio_run("sim")
    if not basarili:
        raise RuntimeError("sim derlenemedi:\n" + cikti[-3000:])


def sim_deney(*argumanlar, metin=()):
    """Sanal cihazda 'program deney ...' çalıştırır, CSV çıktısını pandas DataFrame olarak döndürür.
    metin: metin olarak okunacak sütunlar (numara gibi; boşlar "" olur)."""
    import io
    import pandas as pd
    p = subprocess.run([str(FIRMWARE / ".pio/build/sim/program"), "deney", *map(str, argumanlar)],
                       capture_output=True, text=True, check=True)
    df = pd.read_csv(io.StringIO(p.stdout), dtype={c: str for c in metin})
    for c in metin:
        df[c] = df[c].fillna("")
    return df
