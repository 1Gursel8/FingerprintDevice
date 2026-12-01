"""Örnek öğrenci listesi Excel dosyalarını üretir (gerçek kişi değildir).
Çıktı: WindowsKurulum/ornek_excel/
  ogrenci_listesi_10.xlsx : 10 öğrenci (99020001–99020010)
  ogrenci_listesi_5.xlsx  : bu 10 öğrencinin 5'i (aynı numara ve isimlerle, farklı sırada)"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

KLASOR = Path(__file__).resolve().parents[2] / "WindowsKurulum" / "ornek_excel"
ON = [(99020001, "Ahmet", "Yılmaz"), (99020002, "Ayşe", "Şahin"), (99020003, "Çağrı", "Öztürk"),
      (99020004, "İrem", "Güneş"), (99020005, "Oğuz", "Kılıç"), (99020006, "Şule", "Çetin"),
      (99020007, "Ümit", "Doğan"), (99020008, "Gülşah", "Işık"), (99020009, "Barış", "Aydın"),
      (99020010, "Zeynep", "Koç")]
BES = [ON[i] for i in (7, 1, 4, 9, 3)]


def yaz(ad, liste):
    wb = Workbook()
    ws = wb.active
    ws.title = "Öğrenciler"
    ws.append(["Numara", "Ad", "Soyad"])
    for o in liste:
        ws.append(list(o))
    for h in ws[1]:
        h.font = Font(bold=True)
        h.fill = PatternFill("solid", fgColor="DDE8F8")
    for satir in ws.iter_rows(min_col=1, max_col=1):
        satir[0].number_format = "0"
        satir[0].alignment = Alignment(horizontal="left")
    for kolon, gen in zip("ABC", (14, 16, 16)):
        ws.column_dimensions[kolon].width = gen
    ws.freeze_panes = "A2"
    KLASOR.mkdir(parents=True, exist_ok=True)
    wb.save(KLASOR / ad)
    print("yazıldı:", KLASOR / ad, len(liste), "öğrenci")


if __name__ == "__main__":
    yaz("ogrenci_listesi_10.xlsx", ON)
    yaz("ogrenci_listesi_5.xlsx", BES)
