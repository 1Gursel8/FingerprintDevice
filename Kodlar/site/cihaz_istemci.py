"""cihaz_istemci.py — ESP32 (ya da sanal cihaz) JSON API'sine bağlanan küçük Python istemcisi (Adım 7).

Gerçek cihaz : CihazIstemci("http://192.168.4.1")   (Mac, cihazın Wi-Fi ağı "Yoklama-D1"e bağlı olmalı)
Sanal cihaz  : CihazIstemci("http://127.0.0.1:8080")

Canlı akış: site son olay numarasını saklar ve her saniye olaylar(sonra=son_no) ile yalnız yenilerini çeker.
"""
import requests


class BaglantiHatasi(Exception):
    """Cihaza ulaşılamadı (Wi-Fi bağlı değil, cihaz kapalı, zaman aşımı)."""


class CihazIstemci:
    def __init__(self, adres="http://192.168.4.1", zaman_asimi=2.0):
        self.adres = adres.rstrip("/")
        self.zaman_asimi = zaman_asimi
        self.oturum = requests.Session()

    # --- temel istekler ---
    def _get(self, _uc, metin=False, **sorgu):
        try:
            r = self.oturum.get(self.adres + _uc, params=sorgu, timeout=self.zaman_asimi)
        except requests.RequestException as e:
            raise BaglantiHatasi(str(e)) from e
        if r.status_code == 404:
            return None
        r.encoding = "utf-8"
        return r.text if metin else r.json()

    def komut(self, komut, **alanlar):
        """POST /api/komut — dönen: {"ok": bool, "mesaj": str}"""
        try:
            r = self.oturum.post(self.adres + "/api/komut", json={"komut": komut, **alanlar},
                                 timeout=self.zaman_asimi)
        except requests.RequestException as e:
            raise BaglantiHatasi(str(e)) from e
        r.encoding = "utf-8"
        return r.json()

    # --- okuma uçları ---
    def durum(self):
        return self._get("/api/durum")

    def olaylar(self, sonra=0):
        return self._get("/api/olaylar", sonra=sonra) or []

    def dersler(self):
        return self._get("/api/dersler") or []

    def ogrenciler(self, ders):
        return self._get("/api/ogrenciler", ders=ders) or []

    def tablo(self):
        return self._get("/api/tablo")

    def dosyalar(self, ders):
        return self._get("/api/dosyalar", ders=ders) or []

    def dosya(self, yol):
        """Cihazdaki CSV dosyasının metni (yoksa None)."""
        return self._get("/api/dosya", metin=True, yol=yol)

    def bagli_mi(self):
        try:
            return self.durum() is not None
        except BaglantiHatasi:
            return False

    # --- kısayollar ---
    def ders_ekle(self, kod, ad, ogrenciler):
        """ogrenciler: [{"numara", "ad", "soyad"}, ...]"""
        return self.komut("ders_ekle", kod=kod, ad=ad, ogrenciler=ogrenciler)

    def kayit_baslat(self, ders):
        return self.komut("kayit_baslat", ders=ders)

    def yoklama_baslat(self, ders, baslangic):
        """baslangic: 'YYYY-AA-GG SS:DD'"""
        return self.komut("yoklama_baslat", ders=ders, baslangic=baslangic)

    def sinav_baslat(self, ders, baslangic, satir, sutun):
        return self.komut("sinav_baslat", ders=ders, baslangic=baslangic, satir=satir, sutun=sutun)

    def oturum_bitir(self):
        return self.komut("oturum_bitir")

    def saat_ayarla(self, zaman):
        return self.komut("saat_ayarla", zaman=zaman)

    # --- yalnız sanal cihaz ---
    def sanal_mi(self):
        try:
            return bool(self.komut("sim_bilgi").get("sanal"))
        except (BaglantiHatasi, ValueError):
            return False

    def sahte_okut(self, numara=None, parmak=None):
        return self.komut("sahte_okut", **({"numara": numara} if numara else {"parmak": parmak}))

    def zaman_ilerlet(self, saniye):
        return self.komut("zaman_ilerlet", saniye=saniye)
