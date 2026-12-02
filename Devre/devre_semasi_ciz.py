"""devre_semasi_ciz.py: devre şemasını çizer (Devre/devre_semasi.png).
Çalıştırma (proje kökünde): .venv/bin/python Devre/devre_semasi_ciz.py
Pinler Kodlar/firmware/src/config.h ile aynıdır."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

YAZI, GRI = "#1a1a1a", "#555555"
R3V3, SCL, SDA, UART, GPIO = "#d62728", "#0aa5b5", "#1f5fbf", "#2a8a3a", "#7a4fb5"
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 8})
fig = plt.figure(figsize=(6.3, 3.75))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 63)
ax.set_ylim(0, 37.5)
ax.axis("off")


def kutu(x, y, w, h, renk):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6", fc=renk, ec="#44546a",
                                lw=0.9, zorder=2))


def yaz(x, y, metin, punto=6.5, renk=GRI, hiza="center", **k):
    ax.text(x, y, metin, fontsize=punto, color=renk, ha=hiza, va="center", zorder=5, **k)


def pin(x, y, ad, yon):
    ax.plot(x, y, "o", ms=4, mfc="white", mec=YAZI, mew=0.9, zorder=6)
    ax.text(x + 0.75 * yon, y, ad, fontsize=7, ha="left" if yon > 0 else "right", va="center", zorder=6)


def tel(noktalar, renk):
    ax.plot([n[0] for n in noktalar], [n[1] for n in noktalar], color=renk, lw=1.5, zorder=3, solid_joinstyle="round")


def gnd(x, y, yon):
    d = 1.5 * yon
    ax.plot([x, x + d], [y, y], color=YAZI, lw=1.2, zorder=3)
    for k, h in enumerate((0.85, 0.55, 0.25)):
        ax.plot([x + d + 0.32 * yon * k] * 2, [y - h, y + h], color=YAZI, lw=1.2, zorder=3)


def v3(x, y, yon):
    ax.plot([x, x + 1.2 * yon], [y, y], color=R3V3, lw=1.2, zorder=3)
    ax.text(x + 2.45 * yon, y, "3V3", fontsize=6.5, color="white", weight="bold", ha="center", va="center", zorder=7,
            bbox=dict(boxstyle="round,pad=0.18", fc=R3V3, ec="none"))


def direnc(x, y, deger, yazi_x=None):
    ax.add_patch(Rectangle((x - 1.3, y - 0.5), 2.6, 1.0, fc="#f6deb0", ec="#7a5230", lw=0.9, zorder=5))
    yaz(yazi_x or x, y + 1.15, deger, renk="#7a5230", weight="bold")


# ESP32
kutu(24, 1.6, 14, 34.8, "#eaf1fb")
yaz(31, 35.2, "ESP32 DevKit", 8.5, YAZI, weight="bold")
yaz(31, 33.2, "ESP-WROOM-32")
ax.add_patch(Rectangle((29.4, 0.2), 3.2, 2.2, fc="#b5b5b5", ec=YAZI, lw=0.8, zorder=5))
yaz(31, 3.1, "USB 5 V", renk=YAZI)
SOL, SAG, MOD = 24, 38, 45.8
pin(SAG, 17.2, "3V3", -1)
v3(SAG, 17.2, 1)
pin(SAG, 14.4, "GND", -1)
gnd(SAG, 14.4, 1)

# OLED ve DS3231 (aynı I²C hattı)
kutu(MOD, 26.4, 16.6, 10.4, "#f2effb")
yaz(61.9, 35.6, "OLED", 8, YAZI, "right", weight="bold")
yaz(61.9, 33.9, "SSD1306", hiza="right")
yaz(61.9, 32.5, "0x3C", hiza="right")
pin(MOD, 35.2, "GND", 1), gnd(MOD, 35.2, -1)
pin(MOD, 32.9, "VCC", 1), v3(MOD, 32.9, -1)
pin(MOD, 30.4, "SCL", 1), pin(MOD, 28, "SDA", 1)
kutu(MOD, 15.4, 16.6, 10.0, "#fdf2e6")
yaz(61.9, 24.2, "DS3231", 8, YAZI, "right", weight="bold")
yaz(61.9, 22.5, "RTC, 0x68", hiza="right")
yaz(61.9, 21.1, "pilli", hiza="right")
pin(MOD, 24, "SCL", 1), pin(MOD, 21.7, "SDA", 1)
pin(MOD, 19.3, "VCC", 1), v3(MOD, 19.3, -1)
pin(MOD, 17, "GND", 1), gnd(MOD, 17, -1)
pin(SAG, 30.4, "D22 (SCL)", -1), pin(SAG, 28, "D21 (SDA)", -1)
tel([(SAG, 30.4), (MOD, 30.4)], SCL)
tel([(SAG, 28), (MOD, 28)], SDA)
tel([(43.6, 30.4), (43.6, 28.5)], SCL)   # SDA hattının üstünden geçer, bağlantı yok
tel([(43.6, 27.5), (43.6, 24), (MOD, 24)], SCL)
tel([(41.2, 28), (41.2, 21.7), (MOD, 21.7)], SDA)
ax.plot(43.6, 30.4, "o", ms=4, color=SCL, zorder=6)
ax.plot(41.2, 28, "o", ms=4, color=SDA, zorder=6)

# Parmak izi sensörü
kutu(MOD, 0.6, 16.6, 13.8, "#eaf7ec")
yaz(61.9, 13.2, "AS608", 8, YAZI, "right", weight="bold")
yaz(61.9, 11.5, "parmak izi", hiza="right")
yaz(61.9, 10.1, "57600 baud", hiza="right")
pin(MOD, 13, "V+", 1), v3(MOD, 13, -1)
pin(MOD, 10.9, "T-3V3", 1), v3(MOD, 10.9, -1)
pin(MOD, 8.6, "RX", 1), pin(MOD, 6.4, "TX", 1), pin(MOD, 4.2, "T-OUT", 1)
pin(MOD, 2, "GND", 1), gnd(MOD, 2, -1)
pin(SAG, 8.6, "TX2 (D17)", -1), pin(SAG, 6.4, "RX2 (D16)", -1), pin(SAG, 4.2, "D27", -1)
tel([(SAG, 8.6), (MOD, 8.6)], UART)
tel([(SAG, 6.4), (MOD, 6.4)], UART)
tel([(SAG, 4.2), (MOD, 4.2)], GPIO)
direnc(41.9, 8.6, "1 kΩ", 40.4)

# RGB LED
kutu(0.6, 18.6, 11.2, 16.4, "#fdeeee")
yaz(1.1, 33.8, "RGB LED", 8, YAZI, "left", weight="bold")
yaz(1.1, 32.1, "ortak katot", hiza="left")
for y, renk, gpio, deger in ((29.6, "kırmızı", "D25", "100 Ω"), (26.6, "yeşil", "D26", "100 Ω"),
                             (23.6, "mavi", "D32", "100 Ω")):
    pin(11.8, y, renk, -1), pin(SOL, y, gpio, 1)
    tel([(11.8, y), (SOL, y)], GPIO)
    direnc(18, y, deger)
pin(11.8, 20.6, "katot", -1)
tel([(11.8, 20.6), (19.6, 20.6)], YAZI)   # katot → 220 Ω → GND
direnc(16.2, 20.6, "220 Ω")
gnd(19.6, 20.6, 1)

# Buzzer
kutu(0.6, 3.0, 11.2, 12.2, "#fffbe6")
yaz(1.1, 14, "Aktif", 8, YAZI, "left", weight="bold")
yaz(1.1, 12.4, "buzzer", 8, YAZI, "left", weight="bold")
pin(11.8, 11.4, "I/O", -1), pin(SOL, 11.4, "D13", 1)
tel([(11.8, 11.4), (SOL, 11.4)], GPIO)
pin(11.8, 8.2, "VCC", -1), v3(11.8, 8.2, 1)
pin(11.8, 5.0, "GND", -1), gnd(11.8, 5.0, 1)

fig.savefig(Path(__file__).with_name("devre_semasi.png"), dpi=300)
