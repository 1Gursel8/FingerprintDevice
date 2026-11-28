"""oled.py — cihaz ekranının (128x64 SSD1306) ve RGB LED'in görsel taklidi (rapor görselleri için).
Metin satırları cihazdaki gibi 4 satır (6x13 font ≈ 21 harf) ya da 2 satır + büyük punto."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LED_RENK = {"YESIL": (10, 200, 40), "KIRMIZI": (230, 40, 40), "SARI": (250, 170, 20), "MAVI": (40, 110, 240),
            "SONUK_MAVI": (40, 60, 120), "KAPALI": (60, 60, 60)}
_FONT = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"


def _font(boyut):
    for yol in [_FONT, "/Library/Fonts/Arial Unicode.ttf", "DejaVuSans.ttf"]:
        try:
            return ImageFont.truetype(yol, boyut)
        except OSError:
            continue
    return ImageFont.load_default()


def ekran(satirlar, yol, buyuk="", led="KAPALI", baslik="", bip="", olcek=4):
    """Ekranı PNG olarak kaydeder. led: YESIL/KIRMIZI/SARI/MAVI/SONUK_MAVI; bip: alt yazı (ör. 'ALARM')."""
    W, H = 128, 64
    ek = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(ek)
    kucuk = _font(11)
    n = 2 if buyuk else 4
    for i, s in enumerate(list(satirlar)[:n]):
        s = str(s or "")
        if len(s) > 21:
            s = s[:20] + "."
        d.text((1, 1 + i * 16), s, font=kucuk, fill=(120, 220, 255))
    if buyuk:
        d.text((1, 32), buyuk, font=_font(26), fill=(120, 220, 255))
    ek = ek.resize((W * olcek, H * olcek), Image.NEAREST)
    # çerçeve + LED + başlık
    kenar = 24
    tuval = Image.new("RGB", (W * olcek + 2 * kenar + 120, H * olcek + 2 * kenar + 40), (245, 245, 245))
    tuval.paste(ek, (kenar, kenar + 30))
    d = ImageDraw.Draw(tuval)
    d.rectangle([kenar - 4, kenar + 26, kenar + W * olcek + 3, kenar + 30 + H * olcek + 3], outline=(40, 40, 40), width=4)
    cx, cy = kenar + W * olcek + 60, kenar + 30 + H * olcek // 2 - 20
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=LED_RENK.get(led, (60, 60, 60)), outline=(30, 30, 30), width=3)
    d.text((cx, cy + 40), "LED", font=_font(16), fill=(80, 80, 80), anchor="mm")
    if bip:
        d.text((cx, cy + 64), f"♪ {bip}", font=_font(15), fill=(80, 80, 80), anchor="mm")
    if baslik:
        d.text((kenar, 8), baslik, font=_font(20), fill=(25, 25, 25))
    tuval.save(Path(yol))


def ekranlar_yan_yana(yollar, cikti, sutun=2):
    """Birden çok ekran PNG'sini ızgara halinde birleştirir."""
    res = [Image.open(y) for y in yollar]
    w, h = res[0].size
    satir = (len(res) + sutun - 1) // sutun
    tuval = Image.new("RGB", (w * sutun, h * satir), (255, 255, 255))
    for i, r in enumerate(res):
        tuval.paste(r, ((i % sutun) * w, (i // sutun) * h))
    tuval.save(cikti)
