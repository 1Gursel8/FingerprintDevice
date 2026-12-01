"""gorunum.py — sitenin HTML/tablo yardımcıları: OLED aynası, salon ızgarası, durum renkleri, Excel çıktısı."""
import html
import io

import pandas as pd

# Durum renkleri (yalnız durum için; her zaman etiketle birlikte)
DURUM_RENK = {"GELDI": "#d7f5dc", "GEC_GELDI": "#fff1c7", "GELMEDI": "#fbd9d9", "BEKLENIYOR": "#f1f1f1",
              "YALNIZ_CIKIS": "#ffe0c2",
              "GIRDI": "#d7f5dc"}
DURUM_ETIKET = {"GELDI": "✓ Geldi", "GEC_GELDI": "! Geç geldi", "GELMEDI": "✗ Gelmedi", "BEKLENIYOR": "… Bekleniyor",
                "YALNIZ_CIKIS": "◐ Yalnız çıkış",
                "GIRDI": "✓ Girdi"}
LED_RENK = {"YESIL": "#18c43a", "KIRMIZI": "#e53935", "SARI": "#f9a825", "MAVI": "#2f7cf6", "SONUK_MAVI": "#2c3f73",
            "KAPALI": "#555"}
OLAY_ETIKET = {"GELDI": "✓ Geldi", "GEC_GELDI": "! Geç geldi", "ZATEN_VAR": "↺ Zaten kayıtlı",
               "CIKIS_ALINDI": "✓ Çıkış alındı", "ZATEN_CIKTI": "↺ Çıkışı zaten alınmış",
               "YALNIZ_CIKIS": "◐ Yalnız çıkış (0,5)",
               "GIRIS_KAPANDI": "■ Giriş kapandı", "DERS_ERKEN_BITTI": "■ Ders erken bitirildi",
               "DERSTE_YOK": "✗ Derse kayıtlı değil", "TANINMADI": "✗ Eşleşme yok", "TANINDI": "✓ Tanındı",
               "GIRDI": "✓ Girdi", "HENUZ_ACILMADI": "! Giriş açılmadı", "KAPALI": "✗ Giriş kapandı",
               "SALON_DOLU": "✗ Salon dolu", "KAYDEDILDI": "✓ Parmak kaydedildi", "HATALI_OKUTMA": "! Hatalı okutma",
               "ATLANDI": "→ Atlandı", "TAMAMLANDI": "✓ Kayıt tamamlandı"}

CSS = """
<style>
.oled{background:#000;border:6px solid #2b2b2b;border-radius:8px;width:340px;padding:10px 12px;font-family:Menlo,monospace;
      color:#7fdcff;line-height:1.35}
.oled .s{font-size:15px;white-space:nowrap;overflow:hidden}
.oled .b{font-size:42px;font-weight:700;line-height:1.1}
.led{display:inline-block;width:30px;height:30px;border-radius:50%;border:2px solid #222;vertical-align:middle}
.salon{border-collapse:separate;border-spacing:4px}
.salon td{width:46px;height:34px;text-align:center;border-radius:6px;font-size:12px;font-family:Menlo,monospace}
.salon th{font-size:11px;color:#777;font-weight:500}
.kurs{font-size:12px;color:#777}
</style>
"""


def oled_html(ekran):
    """Cihazın ekranının (ve LED'inin) HTML aynası. ekran: /api/durum['ekran']"""
    satirlar = ekran.get("satirlar", [])
    buyuk = ekran.get("buyuk", "")
    n = 2 if buyuk else 4
    ic = "".join(f'<div class="s">{html.escape(s) or "&nbsp;"}</div>' for s in satirlar[:n])
    if buyuk:
        ic += f'<div class="b">{html.escape(buyuk)}</div>'
    led = LED_RENK.get(ekran.get("renk", "KAPALI"), "#555") if ekran.get("led_yanik", True) else "#222"
    ek = " · yanıp sönüyor" if ekran.get("led_yanip_sonme") else ""
    bip = " · 🔊 buzzer" if ekran.get("buzzer") else ""
    return (f'<div style="display:flex;gap:18px;align-items:center"><div class="oled">{ic}</div>'
            f'<div><span class="led" style="background:{led}"></span>'
            f'<div class="kurs">LED {html.escape(ekran.get("renk", ""))}{ek}{bip}</div></div></div>')


def salon_html(satir, sutun, koltuklar, vurgu=None):
    """Sınav salonu ızgarası. koltuklar: {"C4": "99011010", ...}; vurgu: son giren koltuk"""
    h = '<table class="salon"><tr><th></th>' + "".join(f"<th>{c + 1}</th>" for c in range(sutun)) + "</tr>"
    for r in range(satir):
        harf = chr(65 + r)
        h += f"<tr><th>{harf}</th>"
        for c in range(sutun):
            ad = f"{harf}{c + 1}"
            n = koltuklar.get(ad)
            renk = "#2f7cf6" if ad == vurgu else ("#d7f5dc" if n else "#f3f3f3")
            yazi = "#fff" if ad == vurgu else "#222"
            h += f'<td style="background:{renk};color:{yazi}" title="{ad}">{n[-3:] if n else ""}</td>'
        h += "</tr>"
    return h + "</table><div class='kurs'>A sırası en önde · kutuda numaranın son 3 hanesi · mavi: son giren</div>"


def durum_tablosu(satirlar, sutunlar):
    """Durumu etiketli, satırı renkli pandas Styler."""
    df = pd.DataFrame(satirlar)
    if df.empty:
        return df
    df = df[[c for c in sutunlar if c in df.columns]].copy()
    if "devamsizlik" in df:   # 0 / 0,5 / 1; henüz yoksa boş
        df["devamsizlik"] = df["devamsizlik"].map(
            lambda x: "" if x in (None, "") or pd.isna(x) else f"{float(x):g}".replace(".", ","))
    if "durum" in df:
        renkler = df["durum"].map(DURUM_RENK).fillna("#fff")
        df["durum"] = df["durum"].map(lambda d: DURUM_ETIKET.get(d, d))
        # yazı rengi de verilir: koyu temada varsayılan beyaz yazı açık zeminde okunmaz
        return df.style.apply(lambda s: [f"background-color:{renkler[i]};color:#111111" for i in s.index], axis=0)
    return df


def csv_oku(metin):
    """Cihazdaki ';' ayırıcılı CSV metnini DataFrame'e çevirir."""
    return pd.read_csv(io.StringIO(metin), sep=";", dtype=str, keep_default_na=False)


def excel_bayt(df, sayfa="Tablo"):
    """DataFrame'i durum renkleriyle Excel (.xlsx) baytlarına çevirir."""
    from openpyxl.styles import Font, PatternFill
    tampon = io.BytesIO()
    with pd.ExcelWriter(tampon, engine="openpyxl") as w:
        df.to_excel(w, index=False, sheet_name=sayfa)
        ws = w.sheets[sayfa]
        for hucre in ws[1]:
            hucre.font = Font(bold=True)
        if "durum" in df.columns:
            j = list(df.columns).index("durum") + 1
            for i, d in enumerate(df["durum"], start=2):
                if d in DURUM_RENK:
                    ws.cell(row=i, column=j).fill = PatternFill("solid", fgColor=DURUM_RENK[d][1:])
        for kolon in ws.columns:
            ws.column_dimensions[kolon[0].column_letter].width = max(10, max(len(str(c.value or "")) for c in kolon) + 2)
    return tampon.getvalue()


def ogrenci_listesi_coz(metin):
    """Yapıştırılan / yüklenen öğrenci listesini çözer: 'numara;ad;soyad' (başlık olabilir, ',' de kabul)."""
    ogr = []
    for satir in metin.replace("\r", "").split("\n"):
        satir = satir.strip()
        if not satir:
            continue
        p = [x.strip() for x in (satir.split(";") if ";" in satir else satir.split(","))]
        if len(p) < 3 or not p[0].isdigit():
            continue   # başlık ya da hatalı satır
        ogr.append({"numara": p[0], "ad": p[1], "soyad": p[2]})
    return ogr


def _numara_metni(x):
    """Excel hücresindeki numarayı metne çevirir: 99020001 ve 99020001.0 → '99020001'; metin olduğu gibi kalır."""
    if x is None:
        return ""
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    return str(x).strip()


def ogrenci_excel_coz(bayt):
    """Excel (.xlsx) ilk sayfasından öğrenci listesi. Döner: (öğrenciler, atlanan dolu satır sayısı).
    Başlıkta 'numara/no', 'ad', 'soyad' aranır (sıra önemsiz); başlık yoksa ilk üç sütun numara, ad, soyad sayılır."""
    from openpyxl import load_workbook
    sayfa = load_workbook(io.BytesIO(bayt), read_only=True, data_only=True).worksheets[0]
    satirlar = [s for s in sayfa.iter_rows(values_only=True) if any(h not in (None, "") for h in s)]
    sutun = {"numara": 0, "ad": 1, "soyad": 2}
    adlar = {"numara": {"numara", "no", "öğrenci no", "öğrenci numarası", "ogrenci no", "ogrenci numarasi"},
             "ad": {"ad", "adı", "adi", "isim"}, "soyad": {"soyad", "soyadı", "soyadi", "soyisim"}}
    for i, s in enumerate(satirlar[:10]):   # başlıktan önce birkaç satır (ör. dosya başlığı) olabilir
        hucre = [str(h or "").strip().replace("İ", "i").replace("I", "ı").lower() for h in s]
        yer = {k: next((j for j, h in enumerate(hucre) if h in v), None) for k, v in adlar.items()}
        if None not in yer.values():
            sutun, satirlar = yer, satirlar[i + 1:]
            break
    ogr, atlanan = [], 0
    for s in satirlar:
        al = lambda k: s[sutun[k]] if sutun[k] < len(s) else None  # noqa: E731
        numara, ad, soyad = _numara_metni(al("numara")), str(al("ad") or "").strip(), str(al("soyad") or "").strip()
        if numara.isdigit() and ad and soyad:
            ogr.append({"numara": numara, "ad": ad, "soyad": soyad})
        else:
            atlanan += 1
    return ogr, atlanan


def ogrenci_dosyasi_coz(dosya_adi, bayt):
    """Yüklenen öğrenci listesi (.xlsx / .csv / .txt). Döner: (öğrenciler, atlanan satır sayısı). Okunamazsa ValueError."""
    if dosya_adi.lower().endswith(".xlsx"):
        try:
            return ogrenci_excel_coz(bayt)
        except Exception as e:   # bozuk / şifreli / yanlış uzantılı dosya
            raise ValueError("Excel dosyası okunamadı (.xlsx biçiminde kaydedildiğinden emin olun)") from e
    try:
        metin = bayt.decode("utf-8-sig")
    except UnicodeDecodeError:
        metin = bayt.decode("cp1254", errors="replace")   # Türkçe Windows'ta Excel'in "CSV" kaydı
    return ogrenci_listesi_coz(metin), 0
