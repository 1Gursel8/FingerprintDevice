"""dokuman_olustur.py — Sistem ve kod yapısı dokümanını (PDF) üretir (Adım 9).
Çalıştırma (proje kökünde): .venv/bin/python Kodlar/dokuman/dokuman_olustur.py
Çıktı: Kodlar/dokuman/Sistem_ve_Kod_Dokumani.pdf (+ şekiller Kodlar/dokuman/sekiller/)
Satır ve test sayıları dosyalardan otomatik toplanır; görseller Testler/Çıktılar/ altından alınır.
"""
import csv
import datetime as dt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_CENTER  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import cm  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate,  # noqa: E402
                                Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents  # noqa: E402

KOK = Path(__file__).resolve().parents[2]
D = Path(__file__).parent
SEK = D / "sekiller"
SEK.mkdir(exist_ok=True)
CIK = KOK / "Testler" / "Çıktılar"
FW = KOK / "Kodlar" / "firmware"
CIKTI = D / "Sistem_ve_Kod_Dokumani.pdf"

# ---------------------------------------------------------------- yazı tipleri ve stiller
F = "/System/Library/Fonts/Supplemental/"
pdfmetrics.registerFont(TTFont("Ar", F + "Arial.ttf"))
pdfmetrics.registerFont(TTFont("ArB", F + "Arial Bold.ttf"))
pdfmetrics.registerFont(TTFont("ArI", F + "Arial Italic.ttf"))
pdfmetrics.registerFont(TTFont("Mono", F + "Courier New.ttf"))
pdfmetrics.registerFontFamily("Ar", normal="Ar", bold="ArB", italic="ArI", boldItalic="ArB")

MAVI = colors.HexColor("#1b64be")
GRI = colors.HexColor("#666666")
ACIK = colors.HexColor("#eef3fb")
S = {
    "govde": ParagraphStyle("govde", fontName="Ar", fontSize=10, leading=14.5, spaceAfter=5),
    "madde": ParagraphStyle("madde", fontName="Ar", fontSize=10, leading=14, leftIndent=12, bulletIndent=2,
                            spaceAfter=2),
    "h1": ParagraphStyle("h1", fontName="ArB", fontSize=17, leading=21, textColor=MAVI, spaceBefore=6, spaceAfter=10,
                         keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="ArB", fontSize=12.5, leading=16, textColor=colors.black, spaceBefore=10,
                         spaceAfter=5, keepWithNext=1),
    "h3": ParagraphStyle("h3", fontName="ArB", fontSize=10.5, leading=14, spaceBefore=6, spaceAfter=3, keepWithNext=1),
    "alt": ParagraphStyle("alt", fontName="ArI", fontSize=8.5, leading=11, textColor=GRI, alignment=TA_CENTER,
                          spaceAfter=8),
    "kod": ParagraphStyle("kod", fontName="Mono", fontSize=7.2, leading=9, backColor=colors.HexColor("#f5f5f5"),
                          borderPadding=5, spaceAfter=8, spaceBefore=2),
    "hucre": ParagraphStyle("hucre", fontName="Ar", fontSize=8.3, leading=10.5),
    "hucreB": ParagraphStyle("hucreB", fontName="ArB", fontSize=8.3, leading=10.5),
    "kapak": ParagraphStyle("kapak", fontName="ArB", fontSize=24, leading=30, textColor=MAVI, alignment=TA_CENTER),
    "kapak2": ParagraphStyle("kapak2", fontName="Ar", fontSize=12, leading=17, alignment=TA_CENTER, textColor=GRI),
}

hikaye = []


def p(metin, stil="govde"):
    hikaye.append(Paragraph(metin, S[stil]))


def maddeler(liste):
    for m in liste:
        hikaye.append(Paragraph(m, S["madde"], bulletText="•"))


def h1(metin):
    hikaye.append(Paragraph(metin, S["h1"]))


def h2(metin):
    hikaye.append(Paragraph(metin, S["h2"]))


def h3(metin):
    hikaye.append(Paragraph(metin, S["h3"]))


def kod(metin):
    for satir in metin.strip("\n").split("\n"):
        if len(satir) > 104:   # 7,2 pt Courier ile sayfa genişliği ≈ 108 karakter
            print("UYARI: uzun kod satırı:", satir[:60], len(satir))
    hikaye.append(Preformatted(metin.strip("\n"), S["kod"]))


def tablo(satirlar, genislik, baslik=True):
    veri = [[Paragraph(str(h), S["hucreB" if (baslik and i == 0) else "hucre"]) for h in s]
            for i, s in enumerate(satirlar)]
    t = Table(veri, colWidths=[w * cm for w in genislik], repeatRows=1 if baslik else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cfcfcf")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if baslik:
        st.append(("BACKGROUND", (0, 0), (-1, 0), ACIK))
    t.setStyle(TableStyle(st))
    hikaye.append(t)
    hikaye.append(Spacer(1, 7))


def gorsel(yol, genislik_cm, aciklama=""):
    yol = Path(yol)
    if not yol.exists():
        p(f"<i>(görsel bulunamadı: {yol.name})</i>")
        return
    from PIL import Image as PI
    w, h = PI.open(yol).size
    en = genislik_cm * cm
    boy = en * h / w
    if boy > 22 * cm:
        boy = 22 * cm
        en = boy * w / h
    parca = [Image(str(yol), width=en, height=boy)]
    if aciklama:
        parca.append(Paragraph(aciklama, S["alt"]))
    hikaye.append(KeepTogether(parca))


# ---------------------------------------------------------------- otomatik sayılar
def satir_sayisi(yol):
    return sum(1 for _ in open(yol, encoding="utf-8"))


def test_sayilari():
    """Çıktılar/*/birim_testleri.csv ve pytest.csv dosyalarından geçen/toplam."""
    sonuc = {}
    for k in sorted(CIK.iterdir()):
        for ad in ["birim_testleri.csv", "pytest.csv"]:
            f = k / ad
            if f.exists():
                with open(f, encoding="utf-8-sig") as fp:
                    r = list(csv.reader(fp, delimiter=";"))[1:]
                sonuc[(k.name, ad)] = (sum(1 for x in r if x[1] == "GEÇTİ"), len(r))
    return sonuc


TESTLER = test_sayilari()
C_TOPLAM = sum(v[1] for (k, a), v in TESTLER.items() if a == "birim_testleri.csv")
C_GECEN = sum(v[0] for (k, a), v in TESTLER.items() if a == "birim_testleri.csv")
PY = TESTLER.get(("8_Site", "pytest.csv"), (0, 0))

# ---------------------------------------------------------------- şekiller
RENK = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def kutu(ax, x, y, w, h, metin, renk, yazi="white", boyut=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=renk, ec="white", lw=2))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", fontsize=boyut, color=yazi, weight="bold")


def ok(ax, x1, y1, x2, y2, metin="", cift=False, renk="#555"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="<->" if cift else "->", mutation_scale=13,
                                 color=renk, lw=1.5))
    if metin:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.12, metin, ha="center", fontsize=7.5, color="#333")


def sekil_sistem():
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.axis("off"); ax.set_xlim(0, 11); ax.set_ylim(0, 5.2)
    kutu(ax, 3.9, 1.6, 2.6, 2.0, "ESP32\n(C++ / Arduino)\nkurallar · dosyalar\nWi-Fi AP · web API", RENK[0], boyut=9)
    cev = [("DY50 parmak izi\n(şablonları kendi\niçinde saklar/arar)", 0.2, 3.9, "UART2 57600"),
           ("OLED 128×64", 0.2, 2.65, "I²C"), ("DS3231 saat", 0.2, 1.55, "I²C"),
           ("RGB LED + buzzer", 0.2, 0.45, "PWM / GPIO")]
    for metin, x, y, bag in cev:
        kutu(ax, x, y, 2.4, 0.95, metin, RENK[2], boyut=7.8)
        ok(ax, 2.62, y + 0.47, 3.88, 2.6, bag, cift=True)
    kutu(ax, 4.1, 0.2, 2.2, 0.8, "LittleFS (flash)\nders klasörleri, CSV", RENK[6], boyut=7.8)
    ok(ax, 5.2, 1.58, 5.2, 1.02)
    kutu(ax, 8.2, 2.9, 2.6, 1.3, "Bilgisayar: Streamlit sitesi\n(hoca: mod seçimi,\ncanlı tablolar, indirme)",
         RENK[1], boyut=8)
    kutu(ax, 8.2, 1.0, 2.6, 1.3, "Bilgisayar: sanal ESP32\n(aynı çekirdek kod)\ngeliştirme ve test", RENK[3],
         yazi="#111", boyut=8)
    ok(ax, 6.52, 2.9, 8.18, 3.5, "Wi-Fi 'Yoklama-D1'\nHTTP + JSON", cift=True)
    ok(ax, 9.5, 2.88, 9.5, 2.32, "", cift=True)
    ax.text(9.6, 2.55, "127.0.0.1", fontsize=7.5, color="#333")
    ax.set_title("Sistemin genel yapısı", loc="left", fontsize=12, weight="bold")
    fig.savefig(SEK / "sistem.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def sekil_katman():
    fig, ax = plt.subplots(figsize=(12, 6.4))
    ax.axis("off"); ax.set_xlim(0, 12); ax.set_ylim(0, 6.4)
    ax.add_patch(FancyBboxPatch((0.1, 2.55), 11.8, 3.55, boxstyle="round,pad=0.02", fc="#eef3fb", ec="#9bbbe6", lw=1.5))
    ax.text(0.25, 5.85, "lib/cekirdek — saf C++ (Arduino.h yok): bilgisayarda test edilir, ESP32'de aynen çalışır",
            fontsize=10, weight="bold", color="#1b64be")
    ust = [("cihaz\nmodlar · ekran\nolaylar · komut", RENK[0]), ("api\nHTTP → JSON", RENK[0]),
           ("kayit_modu\nsıralı kayıt", RENK[6]), ("ders_yoklama\n15/30 dk", RENK[6]),
           ("sinav · oturma\npencere · plan", RENK[6])]
    alt = [("parmak_okuyucu\nbloklamayan", RENK[2]), ("tanima\nSearch → öğrenci", RENK[2]),
           ("veri\nCSV biçimleri", RENK[2]), ("desen\nLED · buzzer", RENK[2]), ("zaman · csv\nrastgele", RENK[2])]
    for i, (m, r) in enumerate(ust):
        kutu(ax, 0.35 + i * 2.3, 4.25, 2.1, 1.25, m, r, boyut=8.5)
    for i, (m, r) in enumerate(alt):
        kutu(ax, 0.35 + i * 2.3, 2.8, 2.1, 1.25, m, r, boyut=8.5)
    for metin, x in [("ISensor", 0.6), ("IGeriBildirim", 4.6), ("IDepo", 8.6)]:
        kutu(ax, x, 1.75, 2.8, 0.6, metin + " (arayüz)", RENK[1], boyut=9)
    kutu(ax, 0.1, 0.1, 5.8, 1.35, "ESP32 — src/donanim\nAs608Sensor · OledGeriBildirim\nLittleFsDepo · saat_rtc · web",
         RENK[5], boyut=8.5)
    kutu(ax, 6.1, 0.1, 5.8, 1.35, "Bilgisayar — src/sim + testler\nSahteSensor · SahteGeriBildirim\nDiskDepo · BellekDepo · HTTP",
         RENK[3], yazi="#111", boyut=8.5)
    ax.set_title("Kod katmanları: iş mantığı donanımdan arayüzlerle ayrılır", loc="left", fontsize=12, weight="bold")
    fig.savefig(SEK / "katmanlar.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def sekil_modlar():
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.axis("off"); ax.set_xlim(0, 11); ax.set_ylim(0, 4.2)
    kutu(ax, 4.2, 1.6, 2.6, 1.0, "BEKLEME\n(okutma = tanıma)", RENK[0], boyut=9)
    kutu(ax, 0.3, 3.0, 2.8, 1.0, "KAYIT\nsıralı parmak kaydı", RENK[6], boyut=9)
    kutu(ax, 0.3, 0.2, 2.8, 1.0, "DERS\ngiriş + çıkış okutması", RENK[2], boyut=9)
    kutu(ax, 7.9, 1.6, 2.8, 1.0, "SINAV\n(−15 … +5 dk) + koltuk", RENK[1], boyut=9)
    ok(ax, 4.2, 2.45, 3.1, 3.35, "kayit_baslat")
    ok(ax, 3.1, 3.15, 4.2, 2.3, "kayit_bitir")
    ok(ax, 4.2, 1.75, 3.1, 0.85, "yoklama_baslat")
    ok(ax, 3.1, 0.55, 4.6, 1.58, "bitiş +10 dk / oturum_bitir")
    ok(ax, 6.8, 2.35, 7.9, 2.35, "sinav_baslat")
    ok(ax, 7.9, 1.85, 6.8, 1.85, "+5 dk / oturum_bitir")
    ax.text(5.5, 3.6, "Aynı anda tek mod açık; açık mod bitmeden yenisi başlatılamaz.\n"
                      "Açık DERS/SINAV /oturum.json'a yazılır: elektrik kesilse de kaldığı yerden sürer.",
            ha="center", fontsize=8, color="#333")
    ax.set_title("Cihaz modları ve geçişler (komutlar siteden / seri porttan)", loc="left", fontsize=12, weight="bold")
    fig.savefig(SEK / "modlar.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def sekil_akis():
    fig, ax = plt.subplots(figsize=(11, 2.7))
    ax.axis("off"); ax.set_xlim(0, 11); ax.set_ylim(0, 2.7)
    adim = [("Parmak\nsensörde", "#888"), ("ParmakOkuyucu\nGenImg + Img2Tz", RENK[2]),
            ("tani()\nSearch → şablon\n→ sablonlar.csv", RENK[2]), ("Mod kuralı\nyoklama / sınav", RENK[6]),
            ("Önce dosya\n/<DERS>/…csv", RENK[5]), ("Sonra ekran\nLED · buzzer", RENK[1]),
            ("Olay günlüğü\n→ site (≤1 sn)", RENK[0])]
    for i, (m, r) in enumerate(adim):
        kutu(ax, 0.1 + i * 1.57, 0.8, 1.38, 1.2, m, r, boyut=7.4)
        if i:
            ok(ax, 0.1 + i * 1.57 - 0.18, 1.4, 0.1 + i * 1.57 - 0.01, 1.4)
    ax.text(5.5, 0.35, "Parmak konmasından ekrana ≈0,5 sn (sanal ölçüm; hedef < 1,5 sn) · okutmadan sitede görünmeye "
                       "≤ 1,4 sn (hedef ≤ 3 sn)", ha="center", fontsize=8, color="#333")
    ax.set_title("Bir okutmanın yolculuğu", loc="left", fontsize=12, weight="bold")
    fig.savefig(SEK / "akis.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def sekil_zaman():
    fig, axes = plt.subplots(2, 1, figsize=(11, 2.9), sharex=True)
    for ax, (baslik, dilim) in zip(axes, [
        ("Ders yoklaması", [(-25, -15, "#dddddd", "henüz açılmadı"), (-15, 15, "#0aac23", "GELDİ (0)"),
                            (15, 30, "#fbb315", "GEÇ GELDİ (0,5)"),
                            (30, 35, "#bbbbbb", "kapalı"), (35, 60, "#84b9f3", "ÇIKIŞ OKUTMASI (50 dk'lık ders)")]),
        ("Sınav", [(-25, -15, "#dddddd", "henüz açılmadı"), (-15, 5, "#0aac23", "GİRDİ + plandaki koltuk"),
                   (5, 60, "#bbbbbb", "kapalı → girmeyen GELMEDİ")])]):
        for a, b, r, m in dilim:
            ax.barh(0, b - a, left=a, color=r, height=0.6, edgecolor="white", lw=2)
            ax.text((a + b) / 2, 0, m, ha="center", va="center", fontsize=8, color="#111")
        ax.set_yticks([0]); ax.set_yticklabels([baslik], fontsize=9)
        ax.axvline(0, color="#333", lw=1)
        for s in ["top", "right", "left"]:
            ax.spines[s].set_visible(False)
    axes[1].set_xlabel("başlangıç saatinden itibaren dakika (başlangıç saatini hoca siteden girer)")
    axes[1].set_xlim(-25, 60)
    fig.suptitle("Zaman kuralları", x=0.01, ha="left", fontsize=12, weight="bold")
    fig.tight_layout()
    fig.savefig(SEK / "zaman.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


for f in (sekil_sistem, sekil_katman, sekil_modlar, sekil_akis, sekil_zaman):
    f()

# ================================================================= İÇERİK
# Kapak
hikaye.append(Spacer(1, 5 * cm))
p("Parmak İzi Tabanlı Akıllı Yoklama ve<br/>Sınav Oturma Düzeni Sistemi", "kapak")
hikaye.append(Spacer(1, 0.6 * cm))
p("Sistem Yapısı ve Kod Yapısı Dokümanı", "kapak2")
hikaye.append(Spacer(1, 0.3 * cm))
p("YTÜ BLM4021 Gömülü Sistemler · ESP32 + DY50 (AS608 ailesi) + Streamlit", "kapak2")
hikaye.append(Spacer(1, 4 * cm))
p("Hazırlayanlar: Gürsel Uyanık, Enes İpek", "kapak2")
p(f"Güncelleme: {dt.date.today():%d.%m.%Y} · Sistem breadboard üzerindeki devrede uçtan uca denendi.", "kapak2")
p(f"Otomatik testler: C++ birim {C_GECEN}/{C_TOPLAM} · Python (site + haberleşme) {PY[0]}/{PY[1]}", "kapak2")
hikaye.append(PageBreak())

# İçindekiler
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle("t1", fontName="ArB", fontSize=10.5, leading=16, leftIndent=0),
                   ParagraphStyle("t2", fontName="Ar", fontSize=9.5, leading=13, leftIndent=14)]
hikaye.append(Paragraph("İçindekiler", ParagraphStyle("baslik_toc", parent=S["h1"])))
hikaye.append(toc)
hikaye.append(PageBreak())

# 1 -------------------------------------------------------------------------
h1("1. Projeye genel bakış")
p("Sınıf kapısına konan cihaz, öğrencinin <b>parmak izini</b> okuyarak kim olduğunu bulur; seçilen moda göre "
  "<b>ders yoklaması</b> alır ya da <b>sınavda yoklama + oturma yeri</b> verir. Hoca, bilgisayarında açtığı "
  "<b>Streamlit sitesinden</b> modu ve dersi seçer, başlangıç saatini girer; okutmaları ve tabloları canlı izler, "
  "sonuçları CSV ya da Excel olarak indirir.")
tablo([["Mod", "Ne yapar"],
       ["Kayıt Modu", "Seçilen dersin öğrenci listesi sırayla dolaşılır; her öğrenci aynı parmağı iki kez okutur, "
                      "şablon sensöre, eşleme dosyaya yazılır. Dosyalar ders koduyla adlandırılır."],
       ["Tanıma (bekleme)", "Mod seçilmemişken okutma: eşleşme varsa ekranda öğrenci bilgileri + yeşil LED; yoksa hata "
                            "mesajı + kırmızı LED yanıp söner + buzzer öter."],
       ["Ders Yoklama", "Başlangıçtan 15 dk önce açılır; ilk 15 dk GELDİ (0 devamsızlık), sonraki 15 dk GEÇ GELDİ (0,5); "
                        "30. dakikada giriş kapanır, okutmayan GELMEDİ (1). Çıkış okutması zorunludur (bitiş "
                        "−15 … +10 dk); okutmayan GELDİ 0,5, GEÇ GELDİ 1; girişi olmayıp yalnız çıkış okutan 0,5 devamsızlık alır. Tablo cihazda ve sitede canlı güncellenir."],
       ["Sınav", "Salon (satır × sütun) siteden girilir. Başlangıçtan 15 dk önce ile 5 dk sonra arası okutma = "
                 "yoklama + koltuk. Önceki sınavlarda sağ/sol/ön/arka komşu olanlar yine komşu olmaz."]],
      [3.2, 13.3])
h2("1.1 Temel tasarım kararları")
tablo([["Konu", "Karar", "Neden"],
       ["Dil (ESP32)", "C++ (Arduino-ESP32 2.0.17, PlatformIO)", "Hızlı, makineye yakın, olgun kütüphaneler; "
        "saf C++ iş mantığı bilgisayarda test edilebilir"],
       ["Haberleşme", "Wi-Fi: ESP32 kendi ağını açar (AP), HTTP + JSON", "macOS'ta Bluetooth seri port güvenilmez; "
        "Wi-Fi internet ve okul ağı gerektirmez, Python'dan kolay"],
       ["Site", "Bilgisayarda Python + Streamlit", "Arayüz hızlı yazılır; ESP32 yalnız JSON API sunar"],
       ["Parmak izi eşleştirme", "Sensörün içinde (Search)", "Algoritma sensörün içindedir; ESP32 şablon no → "
        "öğrenci eşlemesini tutar"],
       ["Veri", "ESP32 flash'ında LittleFS, CSV dosyaları", "Ek donanım yok; Excel'de açılabilir"],
       ["Oturma", "Sınav başında plan (rastgele + yerel arama)", "Tam dolu salonda bile çakışmasız (bölüm 4)"],
       ["Test", "Sahte sensör + sanal ESP32 + gerçek devre", "Akış önce sentetik veriyle, sonra gerçek devrede denendi"]],
      [3.0, 5.7, 7.8])
gorsel(SEK / "sistem.png", 16.5, "Şekil 1 — Donanım bileşenleri, cihaz ve bilgisayar tarafı")
hikaye.append(PageBreak())

# 2 -------------------------------------------------------------------------
h1("2. Donanım")
p("Tüm modüller ESP32'nin <b>3V3</b> çıkışından beslenir (5 V rayı kurulmaz). Ayrıntılı bağlantı tablosu "
  "<font name='Mono'>Devre/DEVRE.md</font> dosyasındadır; kodda pinler yalnız "
  "<font name='Mono'>src/config.h</font> içinde tanımlanır.")
gorsel(KOK / "Devre" / "devre_semasi.png", 14.5, "Devre şeması (3V3 etiketleri ve GND sembolleri ortak hatlardır)")
tablo([["Modül", "Bağlantı", "ESP32 pini", "Kodda"],
       ["DY50 parmak izi (AS608 ailesi)", "UART2 (57600 baud); RX hattında 1 kΩ", "RX2=16, TX2=17 (T-OUT=27, kullanılmaz)", "As608Sensor"],
       ["OLED SSD1306 128×64", "I²C 0x3C", "SDA=21, SCL=22", "OledGeriBildirim (U8g2)"],
       ["DS3231 saat (pilli)", "I²C 0x68", "SDA=21, SCL=22", "saat_rtc (RTClib)"],
       ["RGB LED (ortak katot)", "PWM (LEDC 5 kHz, 8 bit); renklerde 100 Ω, katotta 220 Ω", "R=25, G=26, B=32", "OledGeriBildirim"],
       ["Aktif buzzer", "GPIO, HIGH seviyesinde öter", "13", "OledGeriBildirim"]],
      [3.6, 4.2, 4.3, 4.4])
gorsel(KOK / "Devre" / "devre_fotografi.jpg", 11.5, "Breadboard üzerindeki devre")
p("<b>Parmak izi sensörü nasıl çalışır?</b> Sensör parmağın görüntüsünü alır (<i>GenImg</i>), özellik çıkarır (<i>Img2Tz</i>) ve "
  "kendi flash belleğindeki tüm şablonlarla karşılaştırır (<i>Search</i>); ESP32'ye yalnız şablon numarası ve "
  "eşleşme skoru döner. Kayıtta iki okutmadan model oluşturulur (<i>RegModel</i>) ve bir numaraya yazılır "
  "(<i>Store</i>). Bu yüzden \"hafızadaki parmak izleri\" sensörün içindedir; ESP32 "
  "<font name='Mono'>/sablonlar.csv</font> ile <i>şablon no → öğrenci</i> eşlemesini tutar.")

# 3 -------------------------------------------------------------------------
h1("3. Sistem davranışı")
gorsel(SEK / "modlar.png", 16.5, "Şekil 2 — Modlar ve geçişler")
gorsel(SEK / "akis.png", 16.5, "Şekil 3 — Bir okutma: önce dosyaya yazılır, sonra geri bildirim verilir")
h2("3.1 Parmak izi okuma")
p("<font name='Mono'>ParmakOkuyucu</font> bloklamayan bir durum makinesidir: <font name='Mono'>loop()</font> her turda "
  "çağırır, sensöre en çok 100 ms'de bir bakılır. Parmak varsa görüntü alınır ve özellik çıkarılır → <b>HAZIR</b>. "
  "Kötü görüntüde 3 kez denenir, olmazsa <b>KOTU_GORUNTU</b> (\"tekrar okutun\"). Parmak kalkana kadar aynı okutma "
  "ikinci kez işlenmez (<b>KALKTI</b>). Sentetik deneyde %30 kötü görüntü oranında bile okutmaların ≥ %98'i okundu.")
gorsel(CIK / "1_ParmakIziOkuma" / "okuma_zaman_cizelgesi.png", 15, "Şekil 4 — Okuma durum makinesinin olayları")
h2("3.2 Kayıt Modu")
maddeler(["Site dersi ve öğrenci listesini (numara;ad;soyad) gönderir → <font name='Mono'>/&lt;DERS&gt;/ogrenciler.csv"
          "</font>, şablon no başlangıçta 0.",
          "Kayıt başlayınca listede şablonu 0 olan ilk öğrenciye gelinir; OLED'de ad, numara, \"Parmak okutun (1/2)\".",
          "Okutma 1 → sensörde aranır: parmak <b>başka öğrenciye kayıtlıysa reddedilir</b>. Kaldır → okutma 2 → "
          "RegModel (uyuşmazsa aynı öğrenci baştan) → ilk boş şablon numarasına Store.",
          "<b>Önce</b> ders dosyası ve <font name='Mono'>/sablonlar.csv</font> yazılır, <b>sonra</b> \"KAYDEDİLDİ\".",
          "Öğrencinin başka dersten şablonu varsa okutma istenmez, aynı şablon kullanılır. Öğrenci siteden atlanabilir."])
gorsel(CIK / "2_KayitModu" / "kayit_haritasi.png", 16.5,
       "Şekil 5 — İki dersin kaydı sonrası dosyalar (simülasyon): ortak öğrenciler aynı şablonu paylaşır")
h2("3.3 Karşılaştırma ve geri bildirim")
tablo([["Durum", "Ekran", "LED", "Buzzer"],
       ["Eşleşme var", "Ad Soyad / numara / EŞLEŞME VAR / saat", "Yeşil, sabit", "Sessiz"],
       ["Eşleşme yok", "EŞLEŞME YOK / Parmak izi tanınmadı", "Kırmızı, 250 ms yanıp söner", "200 ms öt / 200 ms sus"],
       ["Ders: GELDİ", "Ad Soyad / numara / GELDİ / saat", "Yeşil", "Sessiz"],
       ["Ders: GEÇ GELDİ", "… / GEÇ GELDİ (0,5)", "Sarı", "İki kısa bip"],
       ["Sınav: girdi", "Ad Soyad / numara / koltuk BÜYÜK punto (ör. C4)", "Yeşil", "Sessiz"],
       ["Derse kayıtlı değil, giriş kapandı", "Ad Soyad / mesaj", "Kırmızı yanıp söner", "Alarm"],
       ["Görüntü alınamadı", "Görüntü alınamadı / tekrar okutun", "Sarı", "İki kısa bip"]],
      [3.8, 6.4, 3.4, 2.9])
gorsel(CIK / "4_GeriBildirim" / "ekranlar.png", 13, "Şekil 6 — OLED ekran ve LED taklidi")
p(f"400'er okutmalık dört gürültü seviyesinde (kötü görüntü, yanlış red, yanlış kabul) her okutmanın ekran, LED ve "
  f"buzzer çıktısı beklenenle karşılaştırıldı: 1600/1600 doğru. Gürültüsüz durumda kayıtlı öğrencilerin %100'ü "
  f"doğru kişiye eşlendi, kayıtsızların %100'ü reddedildi.")
hikaye.append(PageBreak())
h2("3.4 Ders Yoklama Modu")
gorsel(SEK / "zaman.png", 16.5, "Şekil 7 — Ders ve sınav zaman kuralları")
maddeler(["Site: ders + <b>başlangıç ve çıkış saati</b> (<font name='Mono'>yoklama_baslat</font>). Oturum o saate göre işler; "
          "yoklama başlangıçtan <b>en erken 15 dk önce</b> açılır (daha önceki okutma \"henüz açılmadı\").",
          "Her okutmada <font name='Mono'>/&lt;DERS&gt;/yoklama_YYYYMMDD_HHMM.csv</font> yeniden yazılır "
          "(numara;ad;soyad;durum;saat;devamsizlik;cikis_saati).",
          "30. dakikada yalnız giriş kapanır: BEKLENİYOR olanlar GELMEDİ (1). Başlangıç ile çıkış saati arası en az 50 dk olmalıdır.",
          "<b>Çıkış okutması</b> ders bitiminden 15 dk önce açılır, 10 dk sonra kapanır. Okutan: GELDİ 0, GEÇ GELDİ 0,5; "
          "okutmayan: 0,5 ve 1. Girişi olmayıp yalnız çıkış okutan: YALNIZ ÇIKIŞ, 0,5.",
          "<b>Dersi erken bitir</b> (<font name='Mono'>ders_erken_bitir</font>): en erken 30. dakikada (giriş kapanınca); bitiş o an olur, "
          "çıkış hemen açılır ve 15 dk açık kalır.",
          "Bitişten 10 dk (erken bitirmede 15 dk) sonra oturum kendiliğinden kapanır; <font name='Mono'>/&lt;DERS&gt;/devamsizlik.csv"
          "</font> dönem toplamına eklenir.",
          "İkinci okutma \"Zaten kayıtlı\", başka dersin öğrencisi \"Bu derse kayıtlı değilsiniz\"."])
gorsel(CIK / "5_DersYoklama" / "oturum1_zaman_cizelgesi.png", 16.5,
       "Şekil 8 — Simülasyon: bir dersin tüm okutmaları ve kararları (5 haftalık simülasyonda 10/10 bağımsız kontrol)")
h2("3.5 Sınav Modu")
maddeler(["Site: ders + başlangıç + salon satır × sütun (<font name='Mono'>sinav_baslat</font>). Cihaz o dersin "
          "<font name='Mono'>sinav_gecmisi.csv</font>'sini okuyup <b>oturma planını</b> hazırlar ve "
          "<font name='Mono'>sinav_…_plan.csv</font>'ye yazar.",
          "Giriş penceresi: başlangıçtan 15 dk önce → 5 dk sonra. Okutma = GİRDİ + plandaki koltuk (OLED'de büyük punto). "
          "Tekrar okutmada aynı koltuk gösterilir.",
          "+5 dk'da kapanış: girmeyenler GELMEDİ; <b>gerçekten oturanların</b> komşu çiftleri geçmişe eklenir.",
          "Elektrik kesilirse aynı plan ve girenler dosyalardan geri yüklenir."])
gorsel(CIK / "6b_SinavModu" / "sinav_duzenleri.png", 16.5,
       "Şekil 9 — Simülasyon: 4 ardışık sınavın gerçek oturma düzenleri (hiçbirinde çakışma yok)")
h2("3.6 Yönetim ve güvenlik")
tablo([["Konu", "Davranış"],
       ["Saat güvenliği", "Saat 2025'ten eskiyse (RTC pilsiz + elektrik kesintisi) OLED'de \"SAATİ EŞİTLEYİN\" ve sarı LED, "
                          "sitede uyarı; saat eşitlenmeden yoklama/sınav başlatılamaz."],
       ["Ortak öğrenci", "Derse eklenirken başka derste parmağı kayıtlı öğrenci hemen eşlenir (\"kayıtlı, ortak\"). Aynı "
                         "numara farklı isimle gelirse uyarı verilir (eşleşme numarayla yapılır)."],
       ["Silme", "Öğrenciyi dersten / dersi silme (yalnız bekleme modunda). Başka dersi kalmayanın parmak izi sensörden "
                 "de silinir; yoklama ve sınav dosyaları korunur."],
       ["Sensörü temizle", "Onaylı (EVET) komut: tüm parmak izleri ve şablon tablosu silinir. Kayıtta sahibi olmayan "
                           "şablon artık engel değildir, üzerine yazılır."],
       ["Tekrar oturum", "Aynı ders ve başlangıç saatiyle ikinci yoklama/sınav reddedilir."],
       ["Başlatma aralığı", "Başlangıç en fazla 30 dk sonrası olabilir; süresi dolmuş başlangıç (yoklamada +30, "
                                 "sınavda +5 dk) reddedilir. Sitede ret sebebi görünür, yoklamada açılış geri sayımı."],
       ["Koltuk yetersiz", "Öğrenci sayısı koltuk sayısından fazlaysa sınav başlamaz; sitede düğme pasif."],
       ["Excel'den liste", "Öğrenci listesi .xlsx (Numara, Ad, Soyad) ya da CSV olarak yüklenir; okunan ve atlanan "
                                "satır sayısı gösterilir. Örnekler: WindowsKurulum/ornek_excel."],
       ["Oturumu bitir", "Ders açıkken onay ister: çıkış okutmalarını beklemeden kapatır, okutmayanlara devamsızlık yazar."],
       ["Bellek", "Olay günlüğü en çok 120 olay; sınav geçmişi satır satır okunup N×N bayt matrisine yazılır."]],
      [3.4, 13.1])
hikaye.append(PageBreak())

# 4 -------------------------------------------------------------------------
h1("4. Oturma algoritması")
p("Salon tek kişilik koltuklardan oluşan bir ızgaradır; koltuk adı satır harfi + sütun numarasıdır (A1 en önde solda). "
  "Bir öğrencinin komşuları sağ, sol, ön ve arka koltuklardır. O dersin <b>önceki tüm sınavlarında</b> komşu olmuş "
  "iki öğrenci yeni sınavda yine komşu olursa buna <b>çakışma</b> denir.")
h2("4.1 Plan yöntemi (cihazın kullandığı)")
kod("""Yerlesim planOlustur(ogrenciler, salon, gecmis, rng, max_adim = 3000):
    1. öğrencileri rastgele koltuklara dağıt               // ilk sınavda geçmiş boş → tamamen rastgele
    2. çakışma > 0 ve adım < max_adim oldukça:
         a. çakışan öğrencilerden birini rastgele seç (koltuk ka)
         b. her kb koltuğu için ka↔kb takasının çakışma farkı (yalnız ka ve kb'ye dokunan çiftler)
         c. en iyi takası uygula (eşitlikte rastgele); iyileşme yoksa küçük olasılıkla rastgele takas
         d. en az çakışmalı düzeni sakla
    3. en iyi düzeni döndür   // okutunca plandaki koltuk verilir; gelmeyenin koltuğu boş kalır""")
p("Geçmiş, öğrenci indeksli bir bayt matrisinde tutulur (sabit zamanlı arama). Mac'te bir plan ortalama 1–2 ms "
  "sürer; ESP32 için en çok 3000 adım sınırı vardır. Karşılaştırma için iki yöntem daha denendi: <b>kuralsız "
  "rastgele</b> ve <b>anlık</b> (okutma anında boş koltuklardan çakışmayanı seçme).")
h2("4.2 Sonuçlar (100 tohum × 8 ardışık sınav)")
gorsel(CIK / "6a_OturmaAlgoritmasi" / "yontem_karsilastirma.png", 16.5,
       "Şekil 10 — Ortalama çakışma: plan yöntemi tam dolu 6×8 salonda bile 8 sınav boyunca 0")
p("Plan yöntemi %62, %83 ve %100 dolu 6×8 salonlarda 8 sınav boyunca <b>her tohumda sıfır çakışma</b> verdi. Küçük "
  "ve tam dolu 5×6 salonda (30 kişi) 6. sınavdan sonra öğrenci çiftlerinin çoğu önceden komşu olduğundan çakışmasız "
  "düzen matematiksel olarak zorlaşır; o zaman en az çakışmalı düzen seçilir. Tüm yerleşimler Python'da bağımsız "
  "olarak yeniden denetlendi; sonuçlar C++ ile birebir aynı çıktı.")
gorsel(CIK / "6a_OturmaAlgoritmasi" / "duzenler_C_algoritma.png", 16.5,
       "Şekil 11 — Karşılaştırma: anlık yöntemde tam dolu salonda çakışmalar (kırmızı) birikir; plan yönteminde oluşmaz")
hikaye.append(PageBreak())

# 5 -------------------------------------------------------------------------
h1("5. Kod yapısı")
h2("5.1 Klasörler")
kod("""Kodlar/
  firmware/                      PlatformIO projesi
    platformio.ini               ortamlar: esp32dev, esp32_sahte, native, sim, ornek_01..08
    src/main.cpp                 ESP32 ana program: kurulum + loop()
    src/config.h                 pinler ve sabitler (Devre/DEVRE.md §1 ile aynı)
    src/donanim/                 gerçek donanım: as608, oled+led+buzzer, littlefs, rtc, web
    src/sim/                     sanal ESP32 (HTTP sunucu) + toplu deneyler + disk deposu
    lib/cekirdek/                saf C++ iş mantığı (bilgisayarda test edilir, ESP32'de aynen çalışır)
    examples/01..08              donanım modül test programları
  site/                          Streamlit sitesi: app.py, gorunum.py, cihaz_istemci.py
  dokuman/                       bu doküman ve üretici betik
Testler/
  native/test_00..08/            C++ birim testleri (Unity, pio test -e native)
  python/                        pytest: haberleşme + site (AppTest)
  adim0..9_*.py, eklenenler_*    test + rapor betikleri;  veri/  sentetik öğrenci verisi
  Çıktılar/<adım>/               RAPOR.md, CSV tablolar, PNG görseller
Devre/                           şema, fotoğraf, bağlantılar ve gerçek devre testleri
Planlama/KARARLAR.md             teknik kararlar ve sistemin kuralları
WindowsKurulum/                  Windows kılavuzu, araçlar, örnek Excel dosyaları""")
gorsel(SEK / "katmanlar.png", 16.5, "Şekil 12 — Katmanlar ve arayüzler")

h2("5.2 Çekirdek modüller (lib/cekirdek)")
ACIKLAMA = {
    "arayuzler.h": "ISensor (AS608 komutları), IGeriBildirim, IDepo arayüzleri; Mesaj yapısı",
    "parmak_okuyucu": "Bloklamayan okuma durum makinesi: HAZIR / KOTU_GORUNTU / KALKTI / SENSOR_HATASI",
    "tanima": "tani(): Search → şablon no → öğrenci; tanımaya göre ekran mesajı",
    "veri": "Dosya biçimleri: dersler.csv, /<DERS>/ogrenciler.csv, sablonlar.csv; dersKoduYap()",
    "kayit_modu": "Sıralı kayıt durum makinesi: OKUT1 → KALDIR → OKUT2 → Store; ortak şablon, atla",
    "ders_yoklama": "yoklamaKurali() (15/30 dk), tablo dosyası, devamsızlık toplamı, yeniden başlatmada devam",
    "oturma": "Salon, koltuk adı, 4-komşuluk, planOlustur() (yerel arama), koltukSec() (anlık), çakışma sayımı",
    "sinav": "sinavPenceresi() (−15/+5), plan + plan dosyası, okutma, kapanışta geçmiş",
    "cihaz": "Beyin: modlar, okutma olaylarını moda yönlendirme, ekran zamanlaması, olay günlüğü, JSON komutları",
    "api": "HTTP uçları → JSON (durum, olaylar, dersler, öğrenciler, tablo, dosyalar, dosya, komut)",
    "desen": "LED ve buzzer zaman desenleri (desenDurumu), UTF-8 güvenli isim kısaltma",
    "zaman": "Epoch ↔ tarih/saat metni (time.h'siz, her platformda aynı)",
    "csv": "';' ayırıcılı CSV okuma/yazma",
    "rastgele.h": "xorshift32 + splitmix tohum: tekrarlanabilir rastgelelik",
    "sahte_sensor": "AS608 taklidi: şablonları içinde tutar; kötü görüntü / FRR / FAR / komut süresi modeli",
    "sahte_geri_bildirim.h": "Ekrana gelen mesajları kaydeden geri bildirim (testler)",
    "bellek_depo.h": "RAM'de dosya deposu (testler)",
}
sat = [["Modül", "Görev", "Satır"]]
for ad, ac in ACIKLAMA.items():
    yollar = [FW / "lib" / "cekirdek" / ad] if "." in ad else [FW / "lib" / "cekirdek" / f"{ad}.h",
                                                               FW / "lib" / "cekirdek" / f"{ad}.cpp"]
    sat.append([ad, ac, str(sum(satir_sayisi(y) for y in yollar if y.exists()))])
tablo(sat, [3.4, 11.6, 1.5])

h2("5.3 Donanım, sanal cihaz ve site")
DIGER = [("src/main.cpp", "Kurulum sırası; loop(): seri komut → web → cihaz.adim()"),
         ("src/config.h", "Pinler, LEDC kanalları, Wi-Fi adı/şifresi"),
         ("src/donanim/as608_sensor.cpp", "ISensor'ı Adafruit Fingerprint ile uygular; kod çevirisi"),
         ("src/donanim/oled_geri_bildirim.cpp", "U8g2 ile ekran (Türkçe _te font), LEDC PWM, buzzer; desen uygulama"),
         ("src/donanim/littlefs_depo.cpp", "IDepo'yu LittleFS ile uygular; klasör oluşturma"),
         ("src/donanim/saat_rtc.cpp", "DS3231 (yoksa millis tabanlı yedek saat)"),
         ("src/donanim/web.cpp", "WiFi.softAP + WebServer; her istek apiIsle()'ye"),
         ("src/sim/sim_main.cpp", "Sanal ESP32: POSIX HTTP sunucusu, sanal saat, sahte okutma"),
         ("src/sim/deneyler.cpp", "Adım 1–6 toplu deneyleri (CSV çıktı)"),
         ("site/app.py", "Streamlit: 6 sayfa, yan panel, canlı fragmanlar"),
         ("site/gorunum.py", "OLED aynası, salon ızgarası, renkli tablo, Excel"),
         ("site/cihaz_istemci.py", "API istemcisi (requests)")]
tablo([["Dosya", "Görev", "Satır"]] + [[a, b, str(satir_sayisi(KOK / "Kodlar" / ("firmware/" + a if a.startswith("src")
                                                                                  else a)))] for a, b in DIGER],
      [5.0, 10.0, 1.5])

h2("5.4 Ana döngü ve bloklamama")
kod("""void loop() {
    uint32_t ms = millis();  int64_t simdi = saat::simdi();
    seri port satırı varsa → JSON komut / "GET /api/..." / (sahte sensörde) parmak <n>
    btn1 / btn2: isteğe bağlı butonlar (devrede yok)
    web::adim(ms, simdi);                       // WebServer.handleClient(): istek → apiIsle()
    cihaz.adim(ms, simdi);                      // kapanışlar, okuyucu, mod kuralı, ekran, LED
}""")
p("Okutma akışında <font name='Mono'>delay()</font> yoktur; sensör en çok 100 ms'de bir yoklanır, LED ve buzzer "
  "desenleri <font name='Mono'>desenDurumu(mesaj, geçen_ms)</font> ile her turda hesaplanır. Web sunucusu da "
  "<font name='Mono'>loop()</font> içinde çalıştığından dosyalara tek bir yerden yazılır; kilit gerekmez.")

h2("5.5 Cihaz dosyaları (LittleFS)")
tablo([["Dosya", "Biçim (';' ayırıcı, UTF-8)", "Ne zaman yazılır"],
       ["/dersler.csv", "kod;ad", "ders_ekle"],
       ["/sablonlar.csv", "sablon_id;numara;ad;soyad", "her yeni parmak kaydında"],
       ["/&lt;DERS&gt;/ogrenciler.csv", "sablon_id;numara;ad;soyad (0 = kayıtsız)", "ders_ekle, kayıt"],
       ["/&lt;DERS&gt;/yoklama_&lt;tarih_saat&gt;.csv", "numara;ad;soyad;durum;saat;devamsizlik;cikis_saati", "her okutma, kapanış"],
       ["/&lt;DERS&gt;/devamsizlik.csv", "numara;ad;soyad;toplam;oturum;geldi;gec;gelmedi;cikis_yok;yalniz_cikis", "yoklama kapanışı"],
       ["/&lt;DERS&gt;/sinav_&lt;tarih_saat&gt;.csv", "numara;ad;soyad;durum;koltuk;saat", "her giriş, kapanış"],
       ["/&lt;DERS&gt;/sinav_&lt;tarih_saat&gt;_plan.csv", "koltuk;numara", "sınav başlangıcı"],
       ["/&lt;DERS&gt;/sinav_gecmisi.csv", "numara1;numara2;sinav", "sınav kapanışı (oturanların komşu çiftleri)"],
       ["/oturum.json", "{tur, ders, baslangic}; derste bitis, cikis_acilis, kapanis; sınavda satir, sutun", "açık oturum varken (yeniden başlatma için)"]],
      [5.3, 6.4, 4.8])

h2("5.6 HTTP API")
tablo([["Uç", "İçerik"],
       ["GET /api/durum", "saat, saat_gecerli, acilis, mod, sensör, ekran (OLED aynası), kayıt ilerlemesi, oturum sayaçları"],
       ["GET /api/olaylar?sonra=N", "N'den sonraki en çok 100 olay — canlı akış (site son no'yu saklar)"],
       ["GET /api/dersler · /api/ogrenciler?ders=", "ders listesi; dersin öğrencileri ve şablon numaraları"],
       ["GET /api/tablo", "açık ya da son ders yoklaması / sınav tablosu (sınavda salon ve koltuklar)"],
       ["GET /api/dosyalar?ders= · /api/dosya?yol=", "ders klasörü; dosyanın kendisi (CSV/Excel indirme)"],
       ["POST /api/komut", "ders_ekle (uyarılarla), kayit_baslat/atla/bitir, yoklama_baslat (sure_dk), ders_erken_bitir, sinav_baslat, "
                           "oturum_bitir, saat_ayarla, ogrenci_sil, ders_sil, sensor_temizle"],
       ["POST /api/komut (yalnız sanal)", "sahte_okut, zaman_ilerlet, hiz, sim_bilgi"]],
      [5.6, 10.9])
kod("""POST /api/komut
     {"komut":"sinav_baslat","ders":"BLM4021","baslangic":"2026-12-04 10:00","satir":5,"sutun":7}
→ {"ok":true,"mesaj":"Sınav: BLM4021 2026-12-04 10:00, plan çakışması 0"}
GET /api/olaylar?sonra=41
→ [{"no":42,"zaman":"2026-12-04 09:51:12","tur":"SINAV","numara":"99011010","ad_soyad":"Gülşah Doğan",
    "durum":"GIRDI","koltuk":"C4", ...}]""")
hikaye.append(PageBreak())

# 6 -------------------------------------------------------------------------
h1("6. Site (Streamlit)")
p("Site bilgisayarda çalışır ve yalnız cihazın API'sini kullanır: adres gerçek cihaz (<font name='Mono'>http://192.168.4.1"
  "</font>) ya da sanal cihaz (<font name='Mono'>http://127.0.0.1:8080</font>) olabilir. Canlı bölümler "
  "<font name='Mono'>st.fragment(run_every=1)</font> ile her saniye yalnız kendini yeniler. Sayfalar: Genel bakış, "
  "Dersler, Kayıt Modu, Ders Yoklama, Sınav, Dosyalar ve raporlar (CSV + Excel indirme).")
gorsel(CIK / "8_Site" / "s4_yoklama.png", 15.5, "Şekil 13 — Ders Yoklama sayfası (canlı süre çubuğu, sayaçlar, tablo)")
gorsel(CIK / "8_Site" / "s6_sinav.png", 15.5, "Şekil 14 — Sınav sayfası (canlı salon ızgarası; mavi: son giren)")
gorsel(CIK / "8_Site" / "s3_genel.png", 15.5, "Şekil 15 — Genel bakış (cihaz ekranının aynası, canlı olay akışı)")
hikaye.append(PageBreak())

# 7 -------------------------------------------------------------------------
h1("7. Test ve simülasyon")
p("Yazılım, devre kurulmadan önce üç katmanda sınandı. (1) <b>C++ birim testleri</b>: çekirdek modüller bilgisayarda "
  "derlenir (<font name='Mono'>pio test -e native</font>). (2) <b>Sanal ESP32</b>: aynı çekirdek + sahte sensör + "
  "diske yazan depo; toplu deneyler binlerce sentetik okutma üretir, sonuçlar Python'da bağımsız olarak yeniden "
  "hesaplanıp karşılaştırılır. (3) <b>Uçtan uca</b>: sanal cihazın HTTP sunucusu + Python istemci + Streamlit "
  "(AppTest ve başsız Chrome).")
ADLAR = {"0_Iskelet": "0 İskelet", "1_ParmakIziOkuma": "1 Parmak izi okuma", "2_KayitModu": "2 Kayıt Modu",
         "3_Karsilastirma": "3 Karşılaştırma", "4_GeriBildirim": "4 Geri bildirim", "5_DersYoklama": "5 Ders Yoklama",
         "6a_OturmaAlgoritmasi": "6a Oturma algoritması", "6b_SinavModu": "6b Sınav Modu",
         "7_Haberlesme": "7 Haberleşme", "8_Site": "8 Site"}
DENEY = {"1_ParmakIziOkuma": "5 × 500 sentetik okutma", "2_KayitModu": "2 ders × 50 kayıt, 8 dosya kontrolü × 20 tohum",
         "3_Karsilastirma": "200 okutma, %100 doğru", "4_GeriBildirim": "4 gürültü × 400 okutma, geri bildirim %100",
         "5_DersYoklama": "5 haftalık oturum, 10 bağımsız kontrol", "6a_OturmaAlgoritmasi": "4 senaryo × 8 sınav × 100 tohum",
         "6b_SinavModu": "4 ardışık sınav, 10 bağımsız kontrol", "7_Haberlesme": "2000 istek, okutma→site ≤ 1,4 sn",
         "8_Site": "uçtan uca senaryo + 6 ekran görüntüsü", "0_Iskelet": "11 ortam derlemesi"}
sat = [["Adım", "Birim testleri (C++)", "Python testleri", "Simülasyon / deney"]]
for k, ad in ADLAR.items():
    b = TESTLER.get((k, "birim_testleri.csv"))
    pt = TESTLER.get((k, "pytest.csv"))
    sat.append([ad, f"{b[0]}/{b[1]}" if b else "—", f"{pt[0]}/{pt[1]}" if pt else "—", DENEY.get(k, "")])
sat.append(["Toplam", f"{C_GECEN}/{C_TOPLAM}", f"{PY[0]}/{PY[1]} (son çalıştırma)", ""])
tablo(sat, [4.0, 3.2, 3.6, 5.7])
p("<b>Testlerin yakaladığı hatalar:</b> yeniden başlatmada yoklama tablosunun okunmadan ezilmesi (birim testi); "
  "küçük tohumlarda rastgele sayı üretecinin zayıf başlaması (deney sonucu teoriyle uyuşmadı → splitmix eklendi); "
  "sanal cihazda art arda iki okutmada parmağın \"kalkmaması\" (pytest). Hepsi düzeltildi.")
p("Her adımın ayrıntılı raporu, tabloları ve görselleri <font name='Mono'>Testler/Çıktılar/&lt;adım&gt;/RAPOR.md</font> "
  "altındadır; betikler yeniden çalıştırılınca aynı sonuçları üretir (sabit tohumlar).")

p("<b>Gerçek devre:</b> Önce her parça kendi test programıyla, sonra sistemin tamamı siteyle birlikte denendi. Parmak "
  "kaydı, giriş ve çıkış okutması, erken bitirme, yalnız çıkış, sınav, Excel işlemleri ve elektrik kesintisinden sonra "
  "devam etme çalıştı. Ayrıntılar <font name='Mono'>Devre/DEVRE.md</font> §3'tedir.")

# 8 -------------------------------------------------------------------------
h1("8. Çalıştırma kılavuzu")
p("Aşağıdaki komutlar macOS içindir. Windows için: <font name='Mono'>WindowsKurulum/WINDOWS_KURULUM.md</font>.")
h3("Bir kez: ortam")
kod("""brew install platformio
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt""")
h3("Testler")
kod("""cd Kodlar/firmware && pio test -e native                # C++ birim testleri
pio run -e sim                                           # sanal cihaz (pio test bu derlemeyi siler)
cd ../.. && .venv/bin/python -m pytest Testler/python -v  # istemci + site
.venv/bin/python Testler/adim6a_oturma.py                # bir adımın raporunu yeniden üretmek""")
h3("Sanal cihaz + site (donanım olmadan)")
kod("""Kodlar/firmware/.pio/build/sim/program --hazir Testler/veri/sentetik_ogrenciler.csv \\
                                       --saat "2026-12-04 09:50"
.venv/bin/streamlit run Kodlar/site/app.py     # yan panel: Parmağı okut, +5 dk""")
h3("Gerçek cihaz")
kod("""cd Kodlar/firmware
pio run -e ornek_02_i2c_tarama -t upload && pio device monitor    # modül testleri: examples/01..08
pio run -e esp32dev -t upload                                       # ana program
Bilgisayar → Wi-Fi "Yoklama-D1" (şifre config.h) → site adresi http://192.168.4.1
Cihazın saati yanlışsa sitede "Saati eşitle"
macOS "Yerel Ağ" izni sorarsa izin verin.""")

# 9 -------------------------------------------------------------------------
h1("9. Sınırlar")
maddeler([
    "Sahte sensörün komut süreleri (GenImg 200, Img2Tz 100, Search 150 ms) varsayımdır; bu yüzden "
    "simülasyondaki okutma süreleri gerçek cihazın ölçümü değildir.",
    "Yanlış red / yanlış kabul oranları gerçek parmaklarla ölçülmedi; deneyler sistemin her sonucu doğru işlediğini "
    "gösterir, sensörün doğruluğunu değil.",
    "Sensör en çok 150 parmak izi saklar.",
    "Gerçek cihazda çalışma denendi; Wi-Fi gecikmesi ve uzun süreli çalışma için sayısal ölçüm yapılmadı.",
    "Salon tek kişilik koltuk ızgarasıdır; çapraz komşuluk sayılmaz (istenirse oturma modülünde tek değişiklik).",
])


# ---------------------------------------------------------------- sayfa düzeni + içindekiler
class Belge(SimpleDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("h1", "h2"):
            self.notify("TOCEntry", (0 if f.style.name == "h1" else 1, f.getPlainText(), self.page))


def sayfa(c, d):
    if d.page == 1:
        return
    c.saveState()
    c.setFont("Ar", 8)
    c.setFillColor(GRI)
    c.drawString(2 * cm, 1.2 * cm, "Parmak İzi Yoklama ve Sınav Oturma Sistemi — Sistem ve Kod Yapısı")
    c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, str(d.page))
    c.restoreState()


belge = Belge(str(CIKTI), pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2 * cm,
              bottomMargin=2 * cm, title="Sistem ve Kod Yapısı Dokümanı", author="BLM4021 proje ekibi")
belge.multiBuild(hikaye, onFirstPage=sayfa, onLaterPages=sayfa)
print("yazıldı:", CIKTI)
