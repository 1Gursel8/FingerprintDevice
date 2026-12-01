# sim_windows.py: sanal cihazı Windows'ta (MinGW g++) derlerken Winsock kütüphanesini ekler.
# -static: program.exe, MinGW DLL'leri PATH'te olmadan da çalışır. macOS/Linux'ta hiçbir şey yapmaz.
import sys

Import("env")  # noqa: F821  (PlatformIO sağlar)

if sys.platform == "win32":
    env.Append(LIBS=["ws2_32"], LINKFLAGS=["-static"])  # noqa: F821
