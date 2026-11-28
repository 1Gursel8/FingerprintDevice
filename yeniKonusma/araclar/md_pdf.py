"""Markdown belgesinden PDF üretir (TESTLER.md → TESTLER.pdf, REHBER.md → PROJE_REHBERI.pdf).

Kullanım (yeniKonusma klasöründe):
    python araclar/sekiller.py sekiller
    python araclar/md_pdf.py TESTLER.md TESTLER.pdf
    python araclar/md_pdf.py REHBER.md PROJE_REHBERI.pdf
Gerekli:   pip install reportlab matplotlib Pillow
Desteklenen markdown: # ## ### #### başlıklar, paragraf, '- ' ve '1. ' listeler, tablolar, ``` kod blokları,
'> ' notlar, ![açıklama](resim.png) görseller, **kalın**, `kod`, [metin](bağlantı).
Kapak: '# ' başlığı ve hemen altındaki '> ' satırları. "İçindekiler" bölümü atlanır (PDF kendi içindekiler sayfasını üretir).
PDF elle düzenlenmez; kaynak .md dosyasıdır.
"""
import os
import re
import sys

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

if len(sys.argv) < 3:
    sys.exit("Kullanım: python araclar/md_pdf.py KAYNAK.md CIKTI.pdf")
KAYNAK, CIKTI = sys.argv[1], sys.argv[2]
KLASOR = os.path.dirname(os.path.abspath(KAYNAK))

FD = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
for ad, dosya in (("DV", "DejaVuSans.ttf"), ("DVB", "DejaVuSans-Bold.ttf"), ("DVI", "DejaVuSans-Oblique.ttf"),
                  ("DVM", "DejaVuSansMono.ttf")):
    pdfmetrics.registerFont(TTFont(ad, os.path.join(FD, dosya)))
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

LACI, MAVI, GRI = colors.HexColor("#1f3b63"), colors.HexColor("#1f77b4"), colors.HexColor("#666666")
st = {
    "baslik": ParagraphStyle("baslik", fontName="DVB", fontSize=26, leading=32, textColor=LACI, alignment=TA_CENTER),
    "alt": ParagraphStyle("alt", fontName="DV", fontSize=12, leading=17, textColor=GRI, alignment=TA_CENTER),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=16, leading=21, textColor=LACI, spaceBefore=4, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=12.5, leading=17, textColor=MAVI, spaceBefore=9, spaceAfter=4,
                         keepWithNext=1),
    "h3": ParagraphStyle("h3", fontName="DVB", fontSize=10.8, leading=14.5, textColor=colors.HexColor("#2b5d8a"),
                         spaceBefore=8, spaceAfter=3, keepWithNext=1),
    "p": ParagraphStyle("p", fontName="DV", fontSize=9.5, leading=13.6, spaceAfter=5),
    "pk": ParagraphStyle("pk", fontName="DV", fontSize=9.5, leading=13.6, spaceAfter=3, spaceBefore=4, keepWithNext=1),
    "li": ParagraphStyle("li", fontName="DV", fontSize=9.5, leading=13.4, leftIndent=15, bulletIndent=4, spaceAfter=2),
    "not": ParagraphStyle("not", fontName="DV", fontSize=9, leading=12.8, textColor=colors.HexColor("#5a3d00"),
                          backColor=colors.HexColor("#fff7e0"), borderColor=colors.HexColor("#f0d48a"), borderWidth=0.7,
                          borderPadding=6, spaceBefore=4, spaceAfter=9),
    "td": ParagraphStyle("td", fontName="DV", fontSize=8, leading=10.2),
    "th": ParagraphStyle("th", fontName="DVB", fontSize=8.2, leading=10.2, textColor=colors.white),
    "kod": ParagraphStyle("kod", fontName="DVM", fontSize=7.8, leading=10, backColor=colors.HexColor("#f4f4f4"),
                          borderPadding=5, spaceBefore=3, spaceAfter=8, leftIndent=4),
    "toc1": ParagraphStyle("toc1", fontName="DV", fontSize=10.5, leading=16, leftIndent=8),
    "toc2": ParagraphStyle("toc2", fontName="DV", fontSize=9, leading=13, leftIndent=24, textColor=GRI),
    "cap": ParagraphStyle("cap", fontName="DVI", fontSize=8.5, leading=11, textColor=GRI, alignment=TA_CENTER, spaceAfter=8),
}
W = A4[0] - 4 * cm


def satir_ici(t, baslik=False):
    """Markdown satır içi biçimlerini reportlab XML'ine çevirir (baslik=True: koyu zemin, açık renk kod)."""
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = t.replace("⛔", "⚠").replace("✅", "✔")   # DejaVu Sans'ta olmayan simgeler
    t = re.sub(r"^\[ \] ", "☐ ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    renk = "#ffe9a8" if baslik else "#7a1f1f"
    t = re.sub(r"`([^`]+)`", lambda m: f"<font face='DVM' color='{renk}'>{m.group(1).replace('*', '&#42;')}</font>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<i>\1</i>", t)
    return t


def tablo(satirlar):
    """'|' ile yazılmış markdown tablosunu reportlab tablosuna çevirir."""
    hucre = [[c.strip() for c in s.strip().strip("|").split("|")] for s in satirlar]
    hucre = [h for i, h in enumerate(hucre) if not (i == 1 and all(re.fullmatch(r":?-+:?", c) for c in h))]
    n = max(len(h) for h in hucre)
    veri = []
    for i, h in enumerate(hucre):
        h = h + [""] * (n - len(h))
        veri.append([Paragraph(satir_ici(c, baslik=(i == 0)), st["th"] if i == 0 else st["td"]) for c in h])
    # sütun genişlikleri: metin uzunluğuna göre orantılı, en az %9
    uz = [max(len(re.sub(r"[`*]", "", hucre[r][c])) if c < len(hucre[r]) else 0 for r in range(len(hucre)))
          for c in range(n)]
    uz = [min(max(u, 6), 60) for u in uz]
    # her sütunun en uzun kelimesi kırılmasın (kalın başlık fontu biraz geniş: 5,4 pt/karakter + dolgu)
    kelime = [max((len(w) for r in range(len(hucre)) if c < len(hucre[r])
                   for w in re.sub(r"[`*]", "", hucre[r][c]).split()), default=4) for c in range(n)]
    en_az = [min(k * 5.4 + 9, W * 0.45) for k in kelime]
    top = sum(uz)
    gen = [max(W * u / top, m) for u, m in zip(uz, en_az)]
    if sum(gen) > W:   # en az genişlikler sığmıyorsa orantılı küçült
        fazla = sum(gen) - W
        esnek = [g - m for g, m in zip(gen, en_az)]
        if sum(esnek) >= fazla:
            gen = [g - fazla * e / sum(esnek) for g, e in zip(gen, esnek)]
        else:
            gen = [g * W / sum(gen) for g in gen]
    else:
        gen = [g * W / sum(gen) for g in gen]
    t = Table(veri, colWidths=gen, repeatRows=1)
    stil = [("BACKGROUND", (0, 0), (-1, 0), LACI), ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c8c8c8")),
            ("LEFTPADDING", (0, 0), (-1, -1), 3.5), ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
            ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2)]
    for i in range(2, len(veri), 2):
        stil.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f5f8fc")))
    t.setStyle(TableStyle(stil))
    return t


def md_to_flowables(metin):
    """Markdown metnini reportlab akış öğelerine çevirir."""
    out = []
    satirlar = metin.split("\n")
    i = 0
    atla = False
    paragraf = []

    def paragraf_bitir():
        if paragraf:
            out.append(Paragraph(satir_ici(" ".join(paragraf)), st["p"]))
            paragraf.clear()

    while i < len(satirlar):
        s = satirlar[i]
        if s.startswith("## İçindekiler"):
            atla = True
            i += 1
            continue
        if atla:
            if s.startswith("---") or s.startswith("## "):
                atla = False
            else:
                i += 1
                continue
        if s.startswith("```"):
            paragraf_bitir()
            kod = []
            i += 1
            while i < len(satirlar) and not satirlar[i].startswith("```"):
                kod.append(satirlar[i])
                i += 1
            out.append(Preformatted("\n".join(kod), st["kod"], maxLineLength=105))
            i += 1
            continue
        if s.startswith("|"):
            paragraf_bitir()
            blok = []
            while i < len(satirlar) and satirlar[i].startswith("|"):
                blok.append(satirlar[i])
                i += 1
            out.append(tablo(blok))
            out.append(Spacer(1, 5))
            continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", s)
        if m:
            paragraf_bitir()
            yol = os.path.join(KLASOR, m.group(2))
            out.append(KeepTogether([resim(yol, W), Paragraph(satir_ici(m.group(1)), st["cap"])]))
            i += 1
            continue
        if s.startswith("# "):
            paragraf_bitir()
            i += 1
            while i < len(satirlar) and (satirlar[i].startswith(">") or not satirlar[i].strip()):
                i += 1
            continue  # belge başlığı ve altındaki notlar kapakta
        if s.startswith("## "):
            paragraf_bitir()
            baslik = s[3:].strip()
            if re.match(r"^\d+\.", baslik) and any(isinstance(o, Paragraph) and o.style.name == "h1" for o in out):
                out.append(PageBreak())
            out.append(Paragraph(satir_ici(baslik), st["h1"]))
        elif s.startswith("### "):
            paragraf_bitir()
            out.append(Paragraph(satir_ici(s[4:].strip()), st["h2"]))
        elif s.startswith("#### "):
            paragraf_bitir()
            out.append(Paragraph(satir_ici(s[5:].strip()), st["h3"]))
        elif s.startswith("> "):
            paragraf_bitir()
            notlar = []
            while i < len(satirlar) and satirlar[i].startswith(">"):
                notlar.append(satirlar[i][1:].strip())
                i += 1
            out.append(Paragraph(satir_ici(" ".join(notlar)), st["not"]))
            continue
        elif re.match(r"^\s*- ", s):
            paragraf_bitir()
            out.append(Paragraph(satir_ici(re.sub(r"^\s*- ", "", s)), st["li"], bulletText="•"))
        elif re.match(r"^\s*\d+\. ", s):
            paragraf_bitir()
            m = re.match(r"^\s*(\d+)\. (.*)", s)
            out.append(Paragraph(satir_ici(m.group(2)), st["li"], bulletText=m.group(1) + "."))
        elif s.strip() == "---" or s.strip() == "":
            paragraf_bitir()
        elif re.match(r"^\*\*T\d+\b", s):
            paragraf_bitir()
            out.append(Paragraph(satir_ici(s), st["h3"]))
        elif re.match(r"^\*\*[^*]+\*\*\s*$", s.strip()):
            # yalnız kalın tek satır (ara başlık): sonraki içerikle aynı sayfada kalsın
            paragraf_bitir()
            out.append(Paragraph(satir_ici(s.strip()), st["pk"]))
        else:
            if s.startswith("**") and paragraf:
                paragraf_bitir()   # "**Beklenen:**" gibi satırlar yeni paragraf başlatır
            paragraf.append(s.strip())
        i += 1
    paragraf_bitir()
    return out


class Belge(BaseDocTemplate):
    def __init__(self, yol, baslik):
        super().__init__(yol, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.9 * cm,
                         bottomMargin=1.8 * cm, title=baslik, author="Proje ekibi")
        self.baslik = baslik
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([PageTemplate("kapak", [fr]), PageTemplate("normal", [fr], onPage=self.alt)])

    def alt(self, c, d):
        c.saveState(); c.setFont("DV", 8); c.setFillColor(GRI)
        c.drawString(2 * cm, 1.1 * cm, f"Parmak İzi Yoklama Sistemi · {self.baslik.split(':')[0]} (kaynak: {os.path.basename(KAYNAK)})")
        c.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Sayfa {d.page}")
        c.setStrokeColor(colors.HexColor("#dddddd")); c.line(2 * cm, 1.4 * cm, A4[0] - 2 * cm, 1.4 * cm)
        c.restoreState()

    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("h1", "h2"):
            self.notify("TOCEntry", (0 if f.style.name == "h1" else 1, f.getPlainText(), self.page))


def resim(yol, gen):
    from PIL import Image as PI
    w, h = PI.open(yol).size
    return Image(yol, width=gen, height=gen * h / w)


def kapak(metin):
    """'# ' başlığı ve altındaki '> ' satırlarından kapak sayfası kurar."""
    satirlar = metin.split("\n")
    baslik, notlar = os.path.splitext(os.path.basename(KAYNAK))[0], []
    for k, s in enumerate(satirlar):
        if s.startswith("# "):
            baslik = s[2:].strip()
            for t in satirlar[k + 1:]:
                if t.startswith(">"):
                    notlar.append(t[1:].strip())
                elif t.strip():
                    break
            break
    out = [Spacer(1, 4 * cm), Paragraph(satir_ici(baslik), st["baslik"]), Spacer(1, 0.4 * cm),
           Paragraph("Parmak İzi Tabanlı Akıllı Yoklama ve Sınav Oturma Düzeni Sistemi", st["alt"]),
           Paragraph("YTÜ BLM4021 Gömülü Sistemler", st["alt"]), Spacer(1, 1.2 * cm)]
    out += [Paragraph(satir_ici(n), st["alt"]) for n in notlar if n]
    return baslik, out


def main():
    metin = open(KAYNAK, encoding="utf-8").read()
    baslik, hikaye = kapak(metin)
    hikaye += [NextPageTemplate("normal"), PageBreak()]
    toc = TableOfContents(); toc.levelStyles = [st["toc1"], st["toc2"]]
    hikaye += [Paragraph("İçindekiler", ParagraphStyle("h1x", parent=st["h1"])), toc, PageBreak()]
    hikaye += md_to_flowables(metin)
    Belge(CIKTI, re.sub(r"[`*]", "", baslik)).multiBuild(hikaye)
    print("PDF:", CIKTI)


if __name__ == "__main__":
    main()
