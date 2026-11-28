"""DEVRE.png üretici (Parmak İzi Yoklama Cihazı).

Kullanım:  python devre_ciz.py [çıktı_yolu]      (gerekli: pip install matplotlib)
Kaynak:    DEVRE_YAPISI.md — devre değişirse önce o dosya, sonra bu betik güncellenir.

Çizim kuralları:
  * Kesişen iki kabloda üstteki kablonun etrafında beyaz boşluk vardır: BAĞLANTI YOK.
  * Dolu nokta (●) = kabloların birleştiği yer: BAĞLANTI VAR.
  * Güç pinleri uzun raylar yerine etiketle gösterilir: kırmızı "3V3" etiketi olan her pin
    ESP32'nin 3V3 pinine, toprak simgesi olan her pin GND'ye gider.
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle

OUT = sys.argv[1] if len(sys.argv) > 1 else "DEVRE.png"

C_3V3, C_5V, C_GND = "#d62728", "#ff7f0e", "#222222"
C_UART, C_I2C_SDA, C_I2C_SCL, C_SIG = "#2ca02c", "#1f77b4", "#17becf", "#9467bd"
C_RES, C_UYARI = "#8c564b", "#c00000"

fig, ax = plt.subplots(figsize=(19, 17))
ax.set_xlim(-6, 184)
ax.set_ylim(-17, 152)
ax.set_aspect("equal")
ax.axis("off")
fig.patch.set_facecolor("white")


def kutu(x, y, w, h, baslik, alt=None, renk="#f2f2f2", hiza="center"):
    """Modül kutusu; başlık kutunun içinde üstte (hiza: left/center/right)."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                                fc=renk, ec="#333", lw=1.8, zorder=2))
    tx = {"left": x + 1.5, "center": x + w / 2, "right": x + w - 1.5}[hiza]
    ax.text(tx, y + h - 1.0, baslik, ha=hiza, va="top", fontsize=12, weight="bold", zorder=5)
    if alt:
        ax.text(tx, y + h - 4.4, alt, ha=hiza, va="top", fontsize=8.4, color="#444", zorder=5)


def pin(x, y, ad, taraf, renk="#333", fs=9.2):
    """taraf: etiketin hangi yönde yazılacağı ('sol' = pinin solunda, 'sag' = sağında)."""
    ax.add_patch(Circle((x, y), 0.7, fc="white", ec=renk, lw=1.7, zorder=9))
    if taraf == "sag":
        ax.text(x + 1.5, y, ad, ha="left", va="center", fontsize=fs, zorder=9)
    else:
        ax.text(x - 1.5, y, ad, ha="right", va="center", fontsize=fs, zorder=9)
    return (x, y)


def tel(noktalar, renk, lw=2.4, ls="-"):
    xs = [p[0] for p in noktalar]
    ys = [p[1] for p in noktalar]
    ax.plot(xs, ys, color=renk, lw=lw, ls=ls, solid_capstyle="round", zorder=4,
            path_effects=[pe.Stroke(linewidth=lw + 4, foreground="white"), pe.Normal()])


def nokta(x, y, renk):
    ax.add_patch(Circle((x, y), 0.65, fc=renk, ec=renk, zorder=8))


def direnc(x, y, deger):
    ax.add_patch(Rectangle((x - 2.4, y - 1.0), 4.8, 2.0, fc="#f5deb3", ec=C_RES, lw=1.5, zorder=7))
    ax.text(x, y + 1.5, deger, ha="center", va="bottom", fontsize=8.4, color=C_RES, weight="bold", zorder=7)


def v33(x, y, yon=1, etiket="3V3"):
    """Pinin yanına kırmızı 3V3 bayrağı. yon=+1 sağa, -1 sola."""
    x2 = x + 4.5 * yon
    tel([(x, y), (x2, y)], C_3V3, lw=2.2)
    ax.text(x2 + 0.6 * yon, y, etiket, ha="left" if yon > 0 else "right", va="center",
            fontsize=8.8, color="white", weight="bold", zorder=9,
            bbox=dict(boxstyle="round,pad=0.25", fc=C_3V3, ec=C_3V3))


def gnd(x, y, yon=1):
    """Pinin yanına toprak simgesi."""
    x2 = x + 4.5 * yon
    tel([(x, y), (x2, y)], C_GND, lw=2.2)
    tel([(x2, y + 1.6), (x2, y - 1.6)], C_GND, lw=2.2)
    tel([(x2 + 0.8 * yon, y + 1.0), (x2 + 0.8 * yon, y - 1.0)], C_GND, lw=2.0)
    tel([(x2 + 1.6 * yon, y + 0.45), (x2 + 1.6 * yon, y - 0.45)], C_GND, lw=1.8)


def etiket_kutusu(x, y, metin, renk, ha="left", ok="sol"):
    """Ağ etiketi: aynı adlı iki etiket arasında kablo var demektir. ok = sinyalin aktığı yön."""
    ax.text(x, y, metin, ha=ha, va="center", fontsize=8.8, color="white", weight="bold", zorder=9,
            bbox=dict(boxstyle=("larrow" if ok == "sol" else "rarrow") + ",pad=0.3", fc=renk, ec=renk))


def kondansator(x, y_ust, y_alt, ad, kutuplu=True):
    """Dikey kondansatör: y_ust (+) ile y_alt (−) arasında."""
    ym = (y_ust + y_alt) / 2
    tel([(x, y_ust), (x, ym + 0.7)], "#555", lw=1.8)
    tel([(x, ym - 0.7), (x, y_alt)], "#555", lw=1.8)
    tel([(x - 1.8, ym + 0.7), (x + 1.8, ym + 0.7)], "#555", lw=2.4)
    tel([(x - 1.8, ym - 0.7), (x + 1.8, ym - 0.7)], "#555", lw=2.4)
    if kutuplu:
        ax.text(x + 2.3, ym + 1.7, "+", fontsize=9, color="#555", weight="bold")
    ax.text(x - 2.5, ym, ad, ha="right", va="center", fontsize=8, color="#555")


# ============================ ESP32 ============================
EX, EY, EW, EH = 74, 20, 32, 120
ax.add_patch(FancyBboxPatch((EX, EY), EW, EH, boxstyle="round,pad=0.3,rounding_size=1.2",
                            fc="#e8f0fb", ec="#333", lw=1.8, zorder=2))
ax.text(EX + EW / 2, EY + EH + 1.0, "ESP32 DevKit V1 (30 pin)", ha="center", va="bottom", fontsize=13, weight="bold")
ax.text(EX + EW / 2, EY + EH - 1.2, "ESP-WROOM-32 · üstten görünüm\nklonlarda pin sırası farklı olabilir:\nkartın üzerindeki yazı esastır",
        ha="center", va="top", fontsize=8.2, color="#444", zorder=5)
ax.add_patch(Rectangle((EX + 9, EY + EH - 15), 14, 4.5, fc="#c9c9c9", ec="#777", zorder=4))
ax.text(EX + 16, EY + EH - 12.75, "anten", ha="center", va="center", fontsize=8, zorder=5)
ax.add_patch(Rectangle((EX + 11, EY - 2.5), 10, 4.5, fc="#aaa", ec="#555", zorder=4))
ax.text(EX + 16, EY - 4, "USB → bilgisayar veya 5 V adaptör\n(cihazın TEK güç girişi)", ha="center", va="top",
        fontsize=8.6, color=C_5V, weight="bold")

SOL = ["EN", "VP 36", "VN 39", "D34", "D35", "D32", "D33", "D25", "D26", "D27",
       "D14", "D12", "D13", "GND", "VIN"]
SAG = ["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "TX2 17", "RX2 16",
       "D4", "D2", "D15", "GND", "3V3"]
KUL_SOL = {"D32", "D33", "D25", "D26", "D27", "D14", "D13", "GND", "VIN"}
KUL_SAG = {"D22", "D21", "TX2 17", "RX2 16", "GND", "3V3"}
SD = {"D23": "boş", "D19": "boş", "D18": "boş", "D5": "boş · strapping"}
STRAP = {"D12", "D2", "D15"}

ESP = {}
Y0, DY = 120, 6.5
for i, ad in enumerate(SOL):
    ESP["L" + ad] = pin(EX + 1.8, Y0 - i * DY, ad, "sag", "#333" if ad in KUL_SOL else "#aaa")
for i, ad in enumerate(SAG):
    ESP["R" + ad] = pin(EX + EW - 1.8, Y0 - i * DY, ad, "sol",
                        "#333" if ad in KUL_SAG else "#aaa")
# Notlar pin etiketinin altında, kutunun içinde
for ad, n in SD.items():
    x, y = ESP["R" + ad]
    ax.text(x - 1.5, y - 2.1, n, ha="right", va="center", fontsize=6.6, color="#999", zorder=9)
for ad in STRAP:
    key = ("L" if ad in SOL else "R") + ad
    x, y = ESP[key]
    sag = key.startswith("R")
    ax.text(x - 1.5 if sag else x + 1.5, y - 2.1, "strapping ✗", ha="right" if sag else "left",
            va="center", fontsize=6.6, color=C_UYARI, zorder=9)

# ESP32 güç pinleri
x3, y3 = ESP["R3V3"]
tel([(x3, y3), (x3 + 7, y3)], C_3V3, lw=3)
ax.text(x3 + 7.6, y3, "3V3 çıkışı → tüm\n\"3V3\" etiketli pinler", ha="left", va="center",
        fontsize=8.4, color="white", weight="bold", zorder=9,
        bbox=dict(boxstyle="round,pad=0.3", fc=C_3V3, ec=C_3V3))
xg, yg = ESP["RGND"]
gnd(xg, yg, 1)
xg2, yg2 = ESP["LGND"]
xv, yv = ESP["LVIN"]
tel([(xg2, yg2), (64, yg2)], C_GND)
nokta(64, yg2, C_GND)
gnd(64, yg2, -1)
tel([(xv, yv), (64, yv)], C_5V)
kondansator(64, yg2, yv, "C1", kutuplu=False)
ymc = (yg2 + yv) / 2
ax.text(66.3, ymc - 1.3, "+", fontsize=10, color="#333", weight="bold", va="center")
ax.text(66.3, ymc + 1.3, "−", fontsize=10, color="#333", weight="bold", va="center")
ax.text(72.5, yv - 3.0, "C1 470 µF / 16 V (önerilen)\n+ ucu VIN, − (çizgili) GND\nVIN'e modül BAĞLANMAZ", ha="right", va="top",
        fontsize=7.8, color=C_5V, weight="bold")

# ============================ RGB LED ============================
LX, LY, LW, LH = 4, 60, 40, 39
kutu(LX, LY, LW, LH, "RGB LED (5 mm, ortak katot)", alt="dirençler LED ile GPIO arasında", renk="#fdf0f0", hiza="left")
yB, yR, yG = ESP["LD32"][1], ESP["LD25"][1], ESP["LD26"][1]
LP = {"B": pin(LX + LW, yB, "B (mavi)", "sol"), "R": pin(LX + LW, yR, "R (kırmızı)", "sol"),
      "G": pin(LX + LW, yG, "G (yeşil)", "sol"), "K": pin(LX + LW, yG - 5, "katot (en uzun bacak)", "sol")}
gnd(LP["K"][0], LP["K"][1], 1)
for ad, gp, r in [("B", "LD32", "100 Ω"), ("R", "LD25", "220 Ω"), ("G", "LD26", "100 Ω")]:
    tel([LP[ad], ESP[gp]], C_SIG)
    direnc(56, LP[ad][1], r)

# ============================ Butonlar ============================
BX, BY, BW, BH = 4, 45.5, 40, 13.5
kutu(BX, BY, BW, BH, "Butonlar", renk="#f4f4f4", hiza="left")
yb1 = ESP["LD14"][1]
BP1 = pin(BX + BW, yb1, "BTN1 (yeşil) cihaz bilgisi", "sol")
BP2 = pin(BX + BW, yb1 - 4.5, "BTN2 (kırmızı) iptal", "sol")
ax.text(BX + 1.5, BY + 2.2, "her butonun diğer ucu → GND", ha="left", va="center", fontsize=8.2)
gnd(BX + 0.2, BY + 2.2, -1)
tel([BP1, ESP["LD14"]], C_SIG)
direnc(56, yb1, "1 kΩ")
y33 = ESP["LD33"][1]
tel([BP2, (55.5, BP2[1])], C_SIG)
direnc(50.5, BP2[1], "1 kΩ")
etiket_kutusu(56, BP2[1], "BTN2·GPIO33", C_SIG, ha="left", ok="sag")
tel([(67, y33), ESP["LD33"]], C_SIG)
etiket_kutusu(66.5, y33, "BTN2·GPIO33", C_SIG, ha="right", ok="sag")

# ============================ Buzzer modülü ============================
ZX, ZY, ZW, ZH = 4, 24, 40, 20.5
kutu(ZX, ZY, ZW, ZH, "Aktif buzzer modülü", alt="sürücülü · 3 pin", renk="#fff8e0", hiza="left")
y13 = ESP["LD13"][1]
ZP_IO = pin(ZX + ZW, y13, "I/O (S)", "sol")
ZP_V = pin(ZX + ZW, y13 - 4.4, "VCC", "sol")
ZP_G = pin(ZX + ZW, y13 - 8.8, "GND", "sol")
tel([ZP_IO, ESP["LD13"]], C_SIG)
v33(ZP_V[0], ZP_V[1], 1)
gnd(ZP_G[0], ZP_G[1], 1)
ax.text(ZX + 1.5, ZY + 2.0, "VCC → 3V3 (5 V DEĞİL)\npin sırası kartın yazısına göre", ha="left", va="bottom",
        fontsize=7.8, color=C_UYARI, weight="bold")

# ============================ OLED ============================
OX, OY, OW, OH = 136, 104.5, 44, 28
kutu(OX, OY, OW, OH, "OLED 0,96\" SSD1306", alt="I²C · adres 0x3C · 128×64", renk="#f3f3fb", hiza="right")
ySCL = ESP["RD22"][1]
OP = {"GND": pin(OX, ySCL + 9.5, "GND", "sag"), "VCC": pin(OX, ySCL + 5, "VCC", "sag"),
      "SCL": pin(OX, ySCL, "SCL", "sag"), "SDA": pin(OX, ySCL - 5, "SDA", "sag")}
ax.text(OX + OW - 1.5, OY + 1.2, "sıra: GND-VCC-SCL-SDA\nGND/VCC ters = OLED yanar", ha="right", va="bottom",
        fontsize=7.6, color=C_UYARI, weight="bold")
gnd(OP["GND"][0], OP["GND"][1], -1)
v33(OP["VCC"][0], OP["VCC"][1], -1)

# ============================ DS3231 ============================
DX, DY_, DW, DH = 136, 80.5, 44, 22
kutu(DX, DY_, DW, DH, "DS3231 RTC", alt="I²C 0x68 · EEPROM 0x57 · CR2032", renk="#fbf3ea", hiza="right")
ySDA = ESP["RD21"][1]
DP = {"SCL": pin(DX, ySDA + 5, "SCL", "sag"), "SDA": pin(DX, ySDA, "SDA", "sag"),
      "VCC": pin(DX, ySDA - 5, "VCC", "sag"), "GND": pin(DX, ySDA - 9.5, "GND", "sag")}
ax.text(DX + DW - 1.5, DY_ + 1.0, "CR2032 takmadan önce\nşarj direncini sök!", ha="right",
        va="bottom", fontsize=7.6, color=C_UYARI, weight="bold")
v33(DP["VCC"][0], DP["VCC"][1], -1)
gnd(DP["GND"][0], DP["GND"][1], -1)

# I²C kabloları
tel([ESP["RD22"], OP["SCL"]], C_I2C_SCL)
tel([ESP["RD21"], DP["SDA"]], C_I2C_SDA)
tel([(114, ySDA), (114, OP["SDA"][1]), OP["SDA"]], C_I2C_SDA)
nokta(114, ySDA, C_I2C_SDA)
tel([(121, ySCL), (121, DP["SCL"][1]), DP["SCL"]], C_I2C_SCL)
nokta(121, ySCL, C_I2C_SCL)
ax.text(107.5, ySCL + 1.5, "SCL", fontsize=8.6, color=C_I2C_SCL, weight="bold")
ax.text(107.5, ySDA - 2.4, "SDA", fontsize=8.6, color=C_I2C_SDA, weight="bold")

# ============================ AS608 ============================
AX, AY, AW, AH = 136, 31, 44, 47
kutu(AX, AY, AW, AH, "AS608 parmak izi", alt="UART 57600 · YALNIZ 3,3 V", renk="#eaf7ea", hiza="right")
yTX2, yRX2 = ESP["RTX2 17"][1], ESP["RRX2 16"][1]
AP = {"V+": pin(AX, yTX2 + 6.5, "V+ (Vi)", "sag"), "RX": pin(AX, yTX2, "RX (sensöre giren)", "sag"),
      "TX": pin(AX, yRX2, "TX (sensörden çıkan)", "sag"), "GND": pin(AX, yRX2 - 6.5, "GND", "sag"),
      "TOUCH": pin(AX, yRX2 - 13, "TOUCH / WAK", "sag"), "VT": pin(AX, yRX2 - 19.5, "Vt / 3V3T (dokunma beslemesi)", "sag", fs=8.4)}
ax.text(AX + AW - 1.5, AY + 1.0, "Kablo renklerine GÜVENME:\nkarttaki yazı / ölçüm esas", ha="right",
        va="bottom", fontsize=7.8, color=C_UYARI, weight="bold")
tel([ESP["RTX2 17"], AP["RX"]], C_UART)
tel([ESP["RRX2 16"], AP["TX"]], C_UART)
ax.text(108, yTX2 + 1.4, "TX2 → sensör RX", fontsize=8, color=C_UART)
ax.text(108, yRX2 - 2.4, "RX2 ← sensör TX", fontsize=8, color=C_UART)
v33(AP["V+"][0], AP["V+"][1], -1)
gnd(AP["GND"][0], AP["GND"][1], -1)
etiket_kutusu(AX - 2.5, AP["TOUCH"][1], "TOUCH·GPIO27", C_SIG, ha="right")
x27, y27 = ESP["LD27"]
tel([(x27, y27), (67, y27)], C_SIG)
etiket_kutusu(66, y27, "TOUCH·GPIO27", C_SIG, ha="right", ok="sag")
# C2: iki paralel kondansatör (C2a 100 µF elektrolitik + C2b 100 nF seramik), AS608'in 3V3 hattı ile GND arası
vx, vy = AP["VT"]
XA, XB, XL = 126.5, 131.5, 121.0              # C2a, C2b konumları ve 3V3 etiketinin bittiği yer
tel([(XL, vy), (vx, vy)], C_3V3, lw=2.2)
ax.text(XL - 0.5, vy, "3V3", ha="right", va="center", fontsize=8.8, color="white", weight="bold", zorder=9,
        bbox=dict(boxstyle="round,pad=0.25", fc=C_3V3, ec=C_3V3))
yg = vy - 7.5
for x in (XA, XB):
    nokta(x, vy, C_3V3)
    kondansator(x, vy, yg, "", kutuplu=False)
    nokta(x, yg, C_GND)
tel([(XA, yg), (XB, yg)], C_GND, lw=2.2)
gnd(XA, yg, -1)
ax.text(XA - 1.2, vy - 2.2, "+", fontsize=9, color="#333", weight="bold", ha="right", va="center")
ax.text(XA - 2.2, vy - 4.6, "C2a 100 µF (kutuplu)", ha="right", va="center", fontsize=7.2, color="#555")
ax.text(XB - 1.2, yg - 1.6, "C2b 100 nF", ha="center", va="top", fontsize=7.2, color="#555")

# ============================ Açıklama kutusu ============================
ax.add_patch(FancyBboxPatch((0, -16), 180, 17, boxstyle="round,pad=0.3", fc="#fafafa", ec="#999", lw=1, zorder=1))
lx, ly = 2, -2.2
for i, (renk, ad) in enumerate([(C_3V3, "3V3 besleme"), (C_GND, "GND (toprak)"), (C_UART, "UART"),
                                (C_I2C_SCL, "I²C SCL"), (C_I2C_SDA, "I²C SDA"), (C_SIG, "GPIO sinyal"),
                                (C_5V, "5 V (yalnız VIN)")]):
    tel([(lx + i * 25, ly), (lx + i * 25 + 5, ly)], renk, lw=3)
    ax.text(lx + i * 25 + 6, ly, ad, va="center", fontsize=9)
ax.text(2, -6.2, "● = bağlantı var  ·  kesişmede beyaz boşluk = bağlantı YOK  ·  aynı yazılı mor etiket çiftleri arasında kablo var (TOUCH·GPIO27, BTN2·GPIO33)  ·  "
        "kırmızı 3V3 etiketi = ESP32 3V3 pini, toprak simgesi = GND", fontsize=8.6, va="center")
ax.text(2, -10.2, "KURALLAR: tüm modüller 3V3'ten beslenir · breadboard'da 5 V rayı YOK · kablo takıp çıkarırken USB çıkarılır · "
        "modüller teker teker eklenir", fontsize=8.8, va="center", color=C_UYARI, weight="bold")
ax.text(2, -14.0, "GPIO27 = INPUT_PULLDOWN (TOUCH büyük ihtimalle aktif HIGH) · GPIO14/33 = INPUT_PULLUP · "
        "buzzer/TOUCH seviyesi Faz 1'de ölçülür · kutulardaki pin sırası ŞEMATİK (fiziksel sıra kartın yazısında)", fontsize=8.6, va="center", color=C_UYARI, weight="bold")

ax.text(90, 148, "Parmak İzi Yoklama Cihazı — Devre Bağlantı Şeması", ha="center", va="bottom", fontsize=18, weight="bold")
ax.text(90, 146.5, "ayrıntılar ve gerekçeler: DEVRE_YAPISI.md", ha="center", va="top", fontsize=10, color="#444")
plt.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="white")
print("yazıldı:", OUT)
