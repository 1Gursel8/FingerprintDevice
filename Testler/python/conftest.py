"""pytest ortak düzeneği: her test için temiz klasörlü sanal cihaz başlatır."""
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "Kodlar" / "site"))
PROGRAM = KOK / "Kodlar" / "firmware" / ".pio" / "build" / "sim" / ("program.exe" if os.name == "nt" else "program")
# pio PATH'te değilse (Windows'ta VS Code eklentisiyle kurulunca) PlatformIO'nun kendi ortamındaki
PIO = shutil.which("pio") or str(Path.home() / ".platformio" / "penv" / ("Scripts/pio.exe" if os.name == "nt"
                                                                        else "bin/pio"))
VERI = KOK / "Testler" / "veri" / "sentetik_ogrenciler.csv"


def bos_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


@pytest.fixture(scope="session", autouse=True)
def sanal_cihazi_derle():
    """Sanal cihazı derler (pio test diğer ortamların derlemesini silebildiği için her oturumda)."""
    subprocess.run([PIO, "run", "-e", "sim"], cwd=KOK / "Kodlar" / "firmware", check=True, capture_output=True)


def _cihaz_baslat(klasor, saat):
    from cihaz_istemci import CihazIstemci
    port = bos_port()
    p = subprocess.Popen([str(PROGRAM), "--port", str(port), "--klasor", str(klasor), "--hazir", str(VERI),
                          "--saat", saat], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    istemci = CihazIstemci(f"http://127.0.0.1:{port}")
    for _ in range(50):
        if istemci.bagli_mi():
            break
        time.sleep(0.05)
    return p, istemci


@pytest.fixture
def sanal_cihaz(tmp_path):
    """Hazır (dersler + kayıtlı parmaklar) sanal cihaz; saat 2026-12-04 12:50. Döner: CihazIstemci"""
    p, istemci = _cihaz_baslat(tmp_path / "cihaz", "2026-12-04 12:50")
    yield istemci
    p.terminate()
    p.wait()


@pytest.fixture
def saati_bozuk_cihaz(tmp_path):
    """Saati geçersiz (2000-01-01: RTC pili yokken elektrik kesilmiş gibi) sanal cihaz."""
    p, istemci = _cihaz_baslat(tmp_path / "cihaz", "2000-01-01 00:05")
    yield istemci
    p.terminate()
    p.wait()
