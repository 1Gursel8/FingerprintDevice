"""seri.py: ESP32'nin seri portunu etkileşimsiz okuyan araç (Claude Code ve betikler için).

`pio device monitor` etkileşimlidir; bu araç belirli süre dinler, isterse komut gönderir ve çıkar.
Port RTS/DTR KAPALI açılır (aksi halde bu kart reset durumunda kalabiliyor).

  python seri.py portlar                                  portları listeler (ESP32 olabilecekleri işaretler)
  python seri.py dinle --port COM15 --sure 15             15 sn dinler
  python seri.py dinle --port COM15 --sure 20 --reset     önce kartı yeniden başlatmayı dener (olmazsa EN'e elle basın)
  python seri.py dinle --port COM15 --sure 10 --gonder "durum" --gonder "GET /api/durum"
  python seri.py dinle --port COM15 --sure 30 --bekle "0x68"   metin gelince hemen biter

Çıkış kodu: 0 tamam · 1 port açılamadı / bağlantı koptu · 2 --bekle metni gelmedi · 3 hiç veri gelmedi
"""
import argparse
import codecs
import sys
import time

import serial
from serial.tools import list_ports

USB_CIPLERI = {0x10C4: "CP210x", 0x1A86: "CH340/CH9102", 0x0403: "FTDI", 0x303A: "Espressif USB"}
SORUNLAR = [
    ("Brownout", "BESLEME YETERSİZ (brownout): kısa, kaliteli USB kablosu / başka port; gerekirse C1-C2 kondansatörleri"),
    ("RTC BULUNAMADI", "DS3231 görünmüyor: SDA=D21 (D19 değil), SCL=D22, 3V3 ve GND kablolarına bakın"),
    ("OLED BULUNAMADI", "OLED başlatılamadı: GND/VCC sırası ve SDA/SCL"),
    ("LittleFS ACILAMADI", "Dosya sistemi açılamadı"),
    ("AS608 CEVAP VERMIYOR", "Sensör cevap vermiyor: TX->D16, RX<-D17 (1 kOhm), V+ ve T-3V3 3V3'te mi?"),
    ("Guru Meditation", "Program çöktü (Guru Meditation): tüm çıktıyı kaydedin"),
    ("waiting for download", "Kart YÜKLEME modunda: BOOT'u bırakıp EN'e basın"),
]


def portlari_listele():
    portlar = list(list_ports.comports())
    if not portlar:
        print("Hiç seri port yok: USB kablosu (veri taşıyan) ve sürücü (CP210x) kontrol edilmeli.")
        return 1
    for p in portlar:
        cip = USB_CIPLERI.get(p.vid)
        print(f"{p.device:12} {p.description}" + (f"   <-- ESP32 olabilir ({cip})" if cip else ""))
    return 0


def dinle(a):
    s = serial.Serial()
    s.port, s.baudrate, s.timeout = a.port, 115200, 0.2
    s.dtr = s.rts = False   # port açılmadan ÖNCE: kart resette kalmasın
    try:
        s.open()
    except (serial.SerialException, OSError) as e:
        print(f"PORT AÇILAMADI ({a.port}): {e}\nAçık monitör / başka program portu kullanıyor olabilir.")
        return 1
    metin, satirlar = "", list(a.gonder)
    cozucu = codecs.getincrementaldecoder("utf-8")("replace")   # Türkçe harf iki parçaya bölünürse bozulmaz
    try:
        if a.reset:      # EN hattı RTS ile çekilir; bu kartta çalışmazsa EN'e elle basılır
            s.rts = True
            time.sleep(0.15)
            s.rts = False
        bas = time.monotonic()
        sonraki = bas + a.gecikme
        while time.monotonic() - bas < a.sure:
            if satirlar and time.monotonic() >= sonraki:
                komut = satirlar.pop(0)
                print(f"\n>>> {komut}", flush=True)
                s.write((komut + "\n").encode("utf-8"))
                sonraki = time.monotonic() + a.aralik
            veri = s.read(s.in_waiting or 1)
            if veri:
                parca = cozucu.decode(veri)
                metin += parca
                print(parca, end="", flush=True)
            if a.bekle and a.bekle in metin and "\n" in metin[metin.index(a.bekle):]:
                break   # satır tamamlanınca: sonuç metnin devamında olabilir (ör. "storeModel(149) = 0")
    except (serial.SerialException, OSError) as e:
        print(f"\nBAĞLANTI KOPTU: {e}\nUSB ya da güç kesildi: USB'yi çıkarıp kabloları kontrol edin.")
        return 1
    finally:
        s.close()

    print("\n--- ÖZET ---")
    print(f"{len(metin)} karakter alındı")
    for isaret, aciklama in SORUNLAR:
        if isaret in metin:
            print(f"SORUN: {aciklama}")
    n = metin.count("rst:0x")
    if n > 1:
        print(f"SORUN: kart dinleme sırasında {n} kez yeniden başladı (bir kez EN/--reset normaldir). "
              "Gevşek kablo ya da besleme: USB'yi çıkarıp kontrol edin")
    if not metin:
        print("SORUN: hiç veri gelmedi. Dinlerken EN'e basın; yine boşsa port, TX0/RX0 ve yüklenen program kontrol edilmeli")
        return 3
    if a.bekle:
        print(f"BEKLENEN METİN {'GELDİ' if a.bekle in metin else 'GELMEDİ'}: {a.bekle}")
        return 0 if a.bekle in metin else 2
    return 0


def main():
    for akis in (sys.stdout, sys.stderr):   # Windows konsolunda Türkçe harfler
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="ESP32 seri port aracı")
    alt = ap.add_subparsers(dest="is_", required=True)
    alt.add_parser("portlar", help="seri portları listele")
    d = alt.add_parser("dinle", help="belirli süre dinle / komut gönder")
    d.add_argument("--port", required=True)
    d.add_argument("--sure", type=float, default=15, help="saniye")
    d.add_argument("--reset", action="store_true", help="başta kartı yeniden başlatmayı dene")
    d.add_argument("--gonder", action="append", default=[], help="gönderilecek satır (birden çok verilebilir)")
    d.add_argument("--gecikme", type=float, default=2, help="ilk komuttan önce bekleme (sn)")
    d.add_argument("--aralik", type=float, default=2, help="komutlar arası bekleme (sn)")
    d.add_argument("--bekle", help="bu metin gelince dinlemeyi bitir")
    a = ap.parse_args()
    return portlari_listele() if a.is_ == "portlar" else dinle(a)


if __name__ == "__main__":
    sys.exit(main())
