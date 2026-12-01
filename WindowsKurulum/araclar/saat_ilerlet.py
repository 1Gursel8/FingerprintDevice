"""saat_ilerlet.py: cihazın saatini ileri alır (50 dk'lık dersi ve çıkış okutmasını beklemeden denemek için).

  python saat_ilerlet.py 20                      20 dakika ileri alır (gerçek cihaz: http://192.168.4.1)
  python saat_ilerlet.py 20 --adres http://127.0.0.1:8080
  python saat_ilerlet.py --esitle                saati bu bilgisayarın saatine geri getirir

YALNIZ TEST DERSİNDE kullanın. Açık oturum varken ileri almak kapanışı tetikleyebilir; saati geri almak ise
kayıtların saatlerini karıştırır. Bu yüzden önce oturumun bitmesini bekleyin, sonra --esitle yapın."""
import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Kodlar" / "site"))
from cihaz_istemci import BaglantiHatasi, CihazIstemci  # noqa: E402


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Cihaz saatini ileri al / eşitle")
    ap.add_argument("dakika", type=int, nargs="?", help="kaç dakika ileri (1-120)")
    ap.add_argument("--esitle", action="store_true", help="bilgisayar saatine eşitle")
    ap.add_argument("--adres", default="http://192.168.4.1")
    a = ap.parse_args()
    if a.esitle == (a.dakika is not None) or (a.dakika is not None and not 1 <= a.dakika <= 120):
        ap.error("1-120 arası dakika YA DA --esitle verin")
    c = CihazIstemci(a.adres)
    try:
        d = c.durum()
        if a.esitle and d["mod"] in ("DERS", "SINAV"):
            print(f"Açık {d['mod']} oturumu var; saat geri alınmadı. Önce oturumun kapanmasını bekleyin.")
            return 1
        if a.esitle:
            yeni = dt.datetime.now()
        else:
            yeni = dt.datetime.strptime(d["saat"], "%Y-%m-%d %H:%M:%S") + dt.timedelta(minutes=a.dakika)
        r = c.saat_ayarla(yeni.strftime("%Y-%m-%d %H:%M:%S"))
    except BaglantiHatasi as e:
        print(f"Cihaza ulaşılamadı ({a.adres}): {e}")
        return 1
    print(f"Önce: {d['saat']}  ->  {r['mesaj']}")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
