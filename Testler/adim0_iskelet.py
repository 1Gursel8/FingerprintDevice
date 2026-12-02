"""Adım 0 — İskelet testi.
Çalıştırma (proje kökünde): .venv/bin/python Testler/adim0_iskelet.py
1) Çekirdek birim testleri (test_00_iskelet)  2) Tüm PlatformIO ortamlarının derlenmesi
3) Sanal cihazın çalışması. Çıktılar: Testler/Çıktılar/0_Iskelet/
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "araclar"))
import rapor  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

K = rapor.cikti_klasoru("0_Iskelet")

# 1) Birim testleri
testler, ok, ham = rapor.pio_test("test_00_iskelet")
(K / "birim_test_cikti.txt").write_text(ham, encoding="utf-8")
md_test = rapor.tablo_kaydet(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.csv")
rapor.tablo_png(testler, ["Test", "Durum", "Ayrıntı"], K / "birim_testleri.png",
                "Adım 0 — çekirdek birim testleri", durum_sutunu=1, genislikler=[3.2, 1.0, 2.0])

# 2) Derlemeler
ORTAMLAR = ["esp32dev", "esp32_sahte", "sim", "ornek_01_blink", "ornek_02_i2c_tarama", "ornek_03_oled",
            "ornek_04_rgb_led", "ornek_05_buzzer", "ornek_06_butonlar", "ornek_07_rtc", "ornek_08_as608"]
derleme = []
for o in ORTAMLAR:
    basarili, ram, flash, _ = rapor.pio_run(o)
    derleme.append([o, "GEÇTİ" if basarili else "KALDI", "-" if ram is None else f"{ram:.1f}",
                    "-" if flash is None else f"{flash:.1f}"])
md_derleme = rapor.tablo_kaydet(derleme, ["Ortam", "Derleme", "RAM %", "Flash %"], K / "derlemeler.csv")
rapor.tablo_png(derleme, ["Ortam", "Derleme", "RAM %", "Flash %"], K / "derlemeler.png",
                "Adım 0 — PlatformIO ortamlarının derlenmesi", durum_sutunu=1, genislikler=[2.6, 1.0, 0.9, 0.9])

# 3) Sanal cihaz
sim = subprocess.run([str(rapor.FIRMWARE / ".pio/build/sim/program")], capture_output=True, text=True)
sim_cikti = sim.stdout.strip()

# 4) Mimari şeması
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 4.6)


def kutu(x, y, w, h, metin, renk):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=renk, ec="white", lw=2))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", fontsize=9, color="white", weight="bold")


kutu(0.2, 3.3, 9.6, 1.0, "lib/cekirdek  (saf C++ — Arduino.h yok)\nKayıt Modu · Tanıma · Ders Yoklama · Sınav/Oturma · API",
     rapor.KATEGORIK[0])
kutu(0.2, 2.1, 3.0, 0.9, "ISensor", rapor.KATEGORIK[1])
kutu(3.5, 2.1, 3.0, 0.9, "IGeriBildirim", rapor.KATEGORIK[1])
kutu(6.8, 2.1, 3.0, 0.9, "IDepo", rapor.KATEGORIK[1])
kutu(0.2, 0.9, 4.6, 0.9, "ESP32 (src/donanim)\nAS608 · OLED+LED+buzzer · LittleFS · WebServer", rapor.KATEGORIK[2])
kutu(5.2, 0.9, 4.6, 0.9, "Mac (sim + testler)\nSahteSensor · konsol · disk/RAM · HTTP 127.0.0.1", rapor.KATEGORIK[6])
ax.text(5, 0.35, "Aynı çekirdek kodu hem kartta hem Mac'te çalışır → donanımsız test ve simülasyon",
        ha="center", color=rapor.IKINCIL, fontsize=9)
ax.set_title("Adım 0 — kod mimarisi (katmanlar)", loc="left")
fig.savefig(K / "mimari.png")
plt.close(fig)

# 5) Rapor
gecen_derleme = sum(1 for d in derleme if d[1] == "GEÇTİ")
rapor.rapor_yaz(K, "Adım 0 — İskelet ve geliştirme ortamı", [
    "## Ne yapıldı\n"
    "- PlatformIO projesi (`Kodlar/firmware`): `esp32dev`, `esp32_sahte`, `native` (birim testleri), `sim` (sanal cihaz), "
    "8 donanım modül test programı (`ornek_*`).\n"
    "- `src/config.h`: pinler [Devre/DEVRE.md](../../../Devre/DEVRE.md) §1 ile aynı.\n"
    "- Çekirdek arayüzler: `ISensor` (AS608 komutları), `IGeriBildirim`, `IDepo`; yardımcılar: zaman, CSV, rastgele, RAM deposu.\n"
    "- `SahteSensor`: AS608 gibi şablonları kendi içinde tutar; kötü görüntü / yanlış red / yanlış kabul oranları ayarlanabilir.",
    "![mimari](mimari.png)",
    f"## Birim testleri\n{rapor.ozet_satiri(testler)}\n\n{md_test}\n![birim](birim_testleri.png)",
    f"## Derlemeler\n**{gecen_derleme}/{len(derleme)} ortam derlendi** (Arduino-ESP32 2.0.17, espressif32 6.x)\n\n"
    f"{md_derleme}\n![derleme](derlemeler.png)",
    f"## Sanal cihaz\n```\n{sim_cikti}\n```",
])
print("Birim:", rapor.ozet_satiri(testler), "| Derleme:", gecen_derleme, "/", len(derleme))
print("Çıktılar:", K)
