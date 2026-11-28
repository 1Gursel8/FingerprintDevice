"""Belgelerdeki şekilleri üretir (REHBER.md ve TESTLER.md bunları kullanır).

Kullanım (yeniKonusma klasöründe):  python araclar/sekiller.py sekiller
Gerekli:  pip install matplotlib
Üretilenler: sistem.png, ders_zaman.png, salon.png, durum.png, test_katmanlari.png
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

plt.rcParams["font.family"] = "DejaVu Sans"
LACI, MAVI, YESIL, SARI, KIRMIZI, GRI = "#1f3b63", "#1f77b4", "#2ca02c", "#e0a800", "#d62728", "#888888"


def kutu(ax, x, y, w, h, metin, renk, yazi="white", boyut=9.5):
    """Yuvarlatılmış köşeli, ortası yazılı kutu çizer."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=renk, ec="none"))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", color=yazi, fontsize=boyut)


def ok(ax, a, b, metin="", renk=LACI, egri=0.0, boyut=8.2):
    """İki nokta arasına ok ve isteğe bağlı etiket çizer."""
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, color=renk, lw=1.4,
                                 connectionstyle=f"arc3,rad={egri}"))
    if metin:
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.17, metin, ha="center", va="bottom", fontsize=boyut, color=renk)


def kaydet(fig, klasor, ad):
    yol = os.path.join(klasor, ad)
    fig.savefig(yol, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("şekil:", yol)


def sistem(klasor):
    """Cihaz, panel ve alıcı arasındaki veri akışı."""
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ax.set_xlim(0, 11); ax.set_ylim(0, 5.6); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.2, 2.9), 10.6, 2.5, boxstyle="round,pad=0.02,rounding_size=0.2",
                                fc="#eef3fa", ec=LACI, lw=1.2))
    ax.text(0.4, 5.15, "ESP32 cihazı · Wi-Fi ağı Yoklama-D1 · 192.168.4.1", fontsize=10, color=LACI, weight="bold")
    kutu(ax, 0.5, 3.4, 1.7, 1.1, "AS608\nparmak izi", MAVI)
    kutu(ax, 2.8, 3.4, 1.7, 1.1, "Kurallar\n(ders/sınav,\noturma)", LACI)
    kutu(ax, 5.1, 3.4, 1.9, 1.1, "kayitlar.csv\n(flash bellek)", "#555555")
    kutu(ax, 7.6, 3.4, 1.5, 1.1, "OLED\nLED · bip", YESIL)
    kutu(ax, 9.3, 3.4, 1.3, 1.1, "Web\npaneli", "#9467bd")
    ok(ax, (2.2, 3.95), (2.8, 3.95))
    ok(ax, (4.5, 3.95), (5.1, 3.95), "1) yaz")
    ok(ax, (7.0, 3.95), (7.6, 3.95), "2) göster")

    ax.add_patch(FancyBboxPatch((0.2, 0.2), 10.6, 1.9, boxstyle="round,pad=0.02,rounding_size=0.2",
                                fc="#f6f6f6", ec=GRI, lw=1.2))
    ax.text(0.4, 1.85, "Hocanın laptopu (Windows), Yoklama-D1 ağına bağlı", fontsize=10, color="#444444", weight="bold")
    kutu(ax, 2.3, 0.45, 2.2, 1.0, "Python alıcı\n(app.py)", LACI)
    kutu(ax, 5.1, 0.45, 1.4, 1.0, "Excel\n.xlsx", YESIL)
    kutu(ax, 6.8, 0.45, 1.4, 1.0, "Canlı\nliste", MAVI)
    kutu(ax, 8.6, 0.45, 2.0, 1.0, "Tarayıcı\n(panel)", "#9467bd")
    ok(ax, (4.5, 0.95), (5.1, 0.95))
    ok(ax, (4.5, 0.6), (6.8, 0.6), egri=0.3)
    ax.add_patch(FancyArrowPatch((9.6, 1.45), (9.95, 3.4), arrowstyle="<|-|>", mutation_scale=13, color="#9467bd", lw=1.4))
    ax.text(9.85, 2.45, "ders/sınav başlat,\nöğrenci kaydı", fontsize=8.2, color="#9467bd", ha="left", va="center")
    ok(ax, (5.6, 3.4), (3.6, 1.45), renk=KIRMIZI)
    ax.text(4.75, 2.45, "alıcı her 1 sn çeker:\nGET /api/kayitlar?sonra=N", fontsize=8.2, color=KIRMIZI, ha="left", va="center")
    kaydet(fig, klasor, "sistem.png")


def ders_zaman(klasor):
    """Ders zaman çizelgesi (100 dk ders örneği)."""
    fig, ax = plt.subplots(figsize=(11, 3.4))
    ax.set_xlim(-8, 125); ax.set_ylim(-1.6, 2.6); ax.axis("off")
    bolumler = [(0, 10, YESIL, "ZAMANINDA"), (10, 15, SARI, "GEÇ"), (15, 100, "#cfd8e3", "ders sürüyor (giriş yok)"),
                (100, 115, "#9ecae1", "çıkış payı")]
    for a, b, renk, ad in bolumler:
        ax.add_patch(Rectangle((a, 1.0), b - a, 0.8, fc=renk, ec="white"))
        if b - a >= 15:
            ax.text((a + b) / 2, 1.4, ad, ha="center", va="center", fontsize=8.5, color="#222222")
    ax.text(5, 1.4, "ZAMAN-\nINDA", ha="center", va="center", fontsize=6.6, color="white", weight="bold")
    ax.text(12.5, 1.4, "GEÇ", ha="center", va="center", fontsize=6.6, color="#222222", weight="bold")
    ax.add_patch(Rectangle((0, -0.2), 70, 0.6, fc="#f4c7c3", ec="white"))
    ax.text(35, 0.1, "çıkış: ERKEN ÇIKIŞ → DEVAMSIZ (kalış < %70)", ha="center", va="center", fontsize=8.3)
    ax.add_patch(Rectangle((70, -0.2), 45, 0.6, fc="#c7e9c0", ec="white"))
    ax.text(92.5, 0.1, "çıkış: KATILDI", ha="center", va="center", fontsize=8.3)
    for t, et in [(0, "Hoca başlatır\n0"), (10, "10"), (15, "15"), (70, "70"), (100, "bitiş\n100"), (115, "kapanış\n115")]:
        ax.plot([t, t], [-0.35, 1.9], color="#444444", lw=0.8, ls=":")
        ax.text(t, 2.0, et, ha="center", va="bottom", fontsize=8.3)
    ax.text(-8, -1.1, "Giriş ilk 15 dk'da · çıkış okutmayan DEVAMSIZ · örnek: 100 dk ders, 0. dakikada giren öğrenci",
            fontsize=8.5, color="#444444")
    kaydet(fig, klasor, "ders_zaman.png")


def salon(klasor):
    """6 sıra × 4 sütun × 2 koltuk salon; C2-Sol'un komşuları işaretli."""
    fig, ax = plt.subplots(figsize=(9, 7.2))
    ax.set_xlim(-0.8, 4 * 2.3 + 0.2); ax.set_ylim(-1.2, 6 * 1.15 + 0.6); ax.axis("off")
    ax.add_patch(Rectangle((2.3, 6 * 1.15 + 0.05), 4.3, 0.35, fc=LACI))
    ax.text(4.45, 6 * 1.15 + 0.22, "TAHTA (ön)", ha="center", va="center", color="white", fontsize=9)
    hedef = (2, 1, 0)              # C2-Sol (sıra C=2, sütun 2 → indeks 1, Sol)
    komsu = {(2, 1, 1), (2, 0, 1), (1, 1, 0), (3, 1, 0)}
    for sira in range(6):
        y = (5 - sira) * 1.15
        ax.text(-0.5, y + 0.4, "ABCDEF"[sira], ha="center", va="center", fontsize=11, weight="bold", color=LACI)
        for sutun in range(4):
            x = sutun * 2.3
            ax.add_patch(Rectangle((x, y), 2.0, 0.8, fc="none", ec="#999999", lw=1))
            for taraf in range(2):
                k = (sira * 4 + sutun) * 2 + taraf
                renk = KIRMIZI if (sira, sutun, taraf) == hedef else ("#f2b134" if (sira, sutun, taraf) in komsu else "#e8eef6")
                ax.add_patch(Rectangle((x + 0.08 + taraf * 0.96, y + 0.08), 0.88, 0.64, fc=renk, ec="none"))
                ad = f"{'ABCDEF'[sira]}{sutun + 1}-{'Sol' if taraf == 0 else 'Sağ'}"
                ax.text(x + 0.52 + taraf * 0.96, y + 0.48, ad, ha="center", va="center", fontsize=7)
                ax.text(x + 0.52 + taraf * 0.96, y + 0.24, str(k), ha="center", va="center", fontsize=6.2, color="#555555")
    for sutun in range(4):
        ax.text(sutun * 2.3 + 1.0, -0.3, f"Sütun {sutun + 1}", ha="center", fontsize=8.5, color="#444444")
    ax.add_patch(Rectangle((0, -1.0), 0.4, 0.3, fc=KIRMIZI)); ax.text(0.5, -0.85, "öğrenci", va="center", fontsize=8.5)
    ax.add_patch(Rectangle((2.0, -1.0), 0.4, 0.3, fc="#f2b134"))
    ax.text(2.5, -0.85, "komşuları: masa eşi, yan masadaki bitişik koltuk, önü, arkası", va="center", fontsize=8.5)
    kaydet(fig, klasor, "salon.png")


def durum(klasor):
    """Cihazın durum makinesi."""
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.6); ax.axis("off")
    kutu(ax, 0.3, 1.5, 2.0, 0.9, "BEKLEME", MAVI)
    kutu(ax, 4.0, 1.5, 2.0, 0.9, "OKUTMA\nara · karar · kaydet", LACI, boyut=8.5)
    kutu(ax, 7.7, 1.5, 2.0, 0.9, "SONUÇ\n(2 sn ekran)", YESIL, boyut=9)
    kutu(ax, 4.0, 0.1, 2.0, 0.8, "KAYIT_1 / KAYIT_2", "#9467bd", boyut=8.5)
    ok(ax, (2.3, 2.05), (4.0, 2.05), "parmak")
    ok(ax, (6.0, 2.05), (7.7, 2.05), "karar")
    ok(ax, (8.7, 2.4), (1.3, 2.4), "süre doldu", egri=0.25)
    ok(ax, (1.8, 1.5), (4.0, 0.75), "", renk="#9467bd", egri=0.15)
    ok(ax, (4.0, 0.3), (1.2, 1.5), "", renk="#9467bd", egri=-0.35)
    ax.text(2.75, 0.62, "panel: kaydet", fontsize=7.8, color="#9467bd", ha="center")
    ax.text(3.3, 0.05, "bitti / BTN2 iptal", fontsize=7.8, color="#9467bd", ha="center")
    kutu(ax, 7.7, 0.1, 2.0, 0.8, "HATA (sensör)", KIRMIZI, boyut=8.5)
    ax.text(8.7, 1.05, "sensör yanıt vermezse; 5 sn'de bir yeniden dener", fontsize=7.8, color=GRI, ha="center")
    kaydet(fig, klasor, "durum.png")


def test_katmanlari(klasor):
    """Test piramidi (TESTLER.md §1)."""
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4.4); ax.axis("off")
    katlar = [("B01–B06 · birim testleri (bilgisayar)", YESIL, "donanımsız · saniyeler · yapay zekâ çalıştırır"),
              ("A01–A05 · alıcı testleri (sahte cihaz)", "#17becf", "donanımsız · yapay zekâ çalıştırır"),
              ("C01–C03 · cihaz, sensörsüz", MAVI, "ESP32 + seri port · ekip"),
              ("D01–D09 · donanım modülleri", "#9467bd", "breadboard · ölçüm · ekip"),
              ("T1–T18 · sistem", KIRMIZI, "gerçek parmak · ekip")]
    for k, (ad, renk, alt) in enumerate(katlar):
        y0, y1 = k * 0.85, k * 0.85 + 0.8
        g0, g1 = 9.6 - k * 1.5, 9.6 - (k + 0.94) * 1.5
        ax.add_patch(Polygon([(5 - g0 / 2, y0), (5 + g0 / 2, y0), (5 + g1 / 2, y1), (5 - g1 / 2, y1)],
                             closed=True, fc=renk, ec="white", alpha=0.9))
        ax.text(5, y0 + 0.52, ad, ha="center", va="center", fontsize=9.2, color="white", weight="bold")
        ax.text(5, y0 + 0.22, alt, ha="center", va="center", fontsize=7.4, color="white")
    kaydet(fig, klasor, "test_katmanlari.png")


def main():
    klasor = sys.argv[1] if len(sys.argv) > 1 else "sekiller"
    os.makedirs(klasor, exist_ok=True)
    for f in (sistem, ders_zaman, salon, durum, test_katmanlari):
        f(klasor)


if __name__ == "__main__":
    main()
