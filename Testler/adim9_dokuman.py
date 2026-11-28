"""Adım 9 — Sistem ve kod yapısı dokümanı (PDF) üretimi ve denetimi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim9_dokuman.py
PDF'i yeniden üretir; bölüm başlıklarını, Türkçe harfleri, görselleri, test sayılarını denetler; sayfa önizlemesi.
Çıktılar: Testler/Çıktılar/9_Dokuman/ (PDF kopyası, sayfa görüntüleri, RAPOR.md)
"""
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
import rapor  # noqa: E402
import pypdfium2 as pdfium  # noqa: E402
from PIL import Image  # noqa: E402
from pypdf import PdfReader  # noqa: E402

K = rapor.cikti_klasoru("9_Dokuman")
PDF = rapor.KOK / "Kodlar" / "dokuman" / "Sistem_ve_Kod_Dokumani.pdf"
subprocess.run([sys.executable, str(rapor.KOK / "Kodlar" / "dokuman" / "dokuman_olustur.py")], check=True,
               capture_output=True)
shutil.copy(PDF, K / PDF.name)

r = PdfReader(PDF)
metin = "\n".join(s.extract_text() for s in r.pages)
gorsel_sayisi = sum(len(s.images) for s in r.pages)
BASLIKLAR = ["1. Projeye genel bakış", "2. Donanım", "3. Sistem davranışı", "4. Oturma algoritması", "5. Kod yapısı",
             "6. Site (Streamlit)", "7. Test ve simülasyon", "8. Çalıştırma kılavuzu", "9. Sınırlar"]
kont = []


def k(ad, kosul, ayrinti=""):
    kont.append([ad, "GEÇTİ" if kosul else "KALDI", ayrinti])


k("PDF üretildi", PDF.exists(), f"{PDF.stat().st_size / 1024:.0f} KB, {len(r.pages)} sayfa")
eksik = [b for b in BASLIKLAR if b not in metin]
k("Tüm ana bölümler var", not eksik, ", ".join(eksik) or f"{len(BASLIKLAR)} bölüm")
k("Türkçe harfler doğru (ç ğ ı İ ö ş ü Ş)", all(h in metin for h in "çğıİöşüŞ"))
k("Görseller gömülü", gorsel_sayisi >= 15, f"{gorsel_sayisi} görsel")
k("İçindekiler sayfa numaraları dolu", "Oturma algoritması" in r.pages[1].extract_text())
testler, _, _ = rapor.pio_test("test_0*")
k("Belgedeki C++ test sayısı güncel", f"{sum(t[1] == 'GEÇTİ' for t in testler)}/{len(testler)}" in metin,
  f"{sum(t[1] == 'GEÇTİ' for t in testler)}/{len(testler)}")

S = K / "sayfalar"
shutil.rmtree(S, ignore_errors=True)
S.mkdir()
d = pdfium.PdfDocument(str(PDF))
for i in range(len(d)):
    d[i].render(scale=1.3).to_pil().save(S / f"s{i + 1:02d}.png")
kucuk = [Image.open(S / f"s{i + 1:02d}.png") for i in range(len(d))]
w, h = kucuk[0].size
sut = 6
tuval = Image.new("RGB", (w * sut // 3, h * ((len(kucuk) + sut - 1) // sut) // 3), "white")
for i, im in enumerate(kucuk):
    tuval.paste(im.resize((w // 3, h // 3)), ((i % sut) * w // 3, (i // sut) * h // 3))
tuval.save(K / "sayfa_onizleme.png")

md_k = rapor.tablo_kaydet(kont, ["Kontrol", "Durum", "Ayrıntı"], K / "kontroller.csv")
rapor.tablo_png(kont, ["Kontrol", "Durum", "Ayrıntı"], K / "kontroller.png", "Adım 9 — PDF doküman denetimi",
                durum_sutunu=1, genislikler=[4.0, 0.9, 3.0])
rapor.rapor_yaz(K, "Adım 9 — Sistem ve kod yapısı dokümanı", [
    f"**Doküman:** `Kodlar/dokuman/Sistem_ve_Kod_Dokumani.pdf` (kopyası bu klasörde), {len(r.pages)} sayfa.\n\n"
    "Üretici betik: `.venv/bin/python Kodlar/dokuman/dokuman_olustur.py` — satır ve test sayıları dosyalardan otomatik "
    "toplanır, şekiller yeniden çizilir, adım görselleri `Testler/Çıktılar/` altından alınır; kod değişince yeniden "
    "çalıştırmak yeterlidir.",
    "## İçerik\n1. Projeye genel bakış ve tasarım kararları · 2. Donanım (pinler, AS608'in çalışması) · "
    "3. Sistem davranışı (okuma, Kayıt Modu, karşılaştırma ve geri bildirim, Ders Yoklama, Sınav) · "
    "4. Oturma algoritması (yöntem, sonuçlar) · 5. Kod yapısı (klasörler, katmanlar, modüller ve satır sayıları, ana "
    "döngü, cihaz dosyaları, HTTP API) · 6. Site · 7. Test ve simülasyon · 8. Çalıştırma kılavuzu · 9. Sınırlar",
    f"## Denetim\n{md_k}\n![kontroller](kontroller.png)",
    "## Sayfalar\n![önizleme](sayfa_onizleme.png)",
])
for x in kont:
    print(x)
