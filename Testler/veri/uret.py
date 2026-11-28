"""Sentetik öğrenci verisi üretir (gerçek kişi değildir; numaralar 99011xxx aralığında).
Çıktı: Testler/veri/sentetik_ogrenciler.csv  (numara;ad;soyad;dersler)
  BLM4021 Gömülü Sistemler : öğrenci 1–30
  BLM3011 Mikroişlemciler  : öğrenci 21–40  (21–30 iki derste ortak)
Her çalıştırmada aynı çıktı."""
from pathlib import Path

AD = ["Ahmet", "Ayşe", "Mehmet", "Zeynep", "Mustafa", "Elif", "Emre", "Büşra", "Can", "Gülşah",
      "Oğuz", "İpek", "Şule", "Çağrı", "Ümit", "Özge", "Barış", "Derya", "Kerem", "Selin",
      "Tuğba", "Yiğit", "Irmak", "Hakan", "Nur", "Deniz", "Ece", "Furkan", "Gizem", "Hüseyin",
      "Melis", "Onur", "Pınar", "Sena", "Tolga", "Ufuk", "Yasemin", "Kaan", "Leyla", "Berk"]
SOYAD = ["Yılmaz", "Demir", "Kaya", "Şahin", "Çelik", "Yıldız", "Öztürk", "Aydın", "Arslan", "Doğan",
         "Kılıç", "Aslan", "Çetin", "Kara", "Koç", "Kurt", "Özdemir", "Şimşek", "Polat", "Güneş",
         "Erdoğan", "Akın", "Ünal", "Işık", "Bulut", "Tekin", "Korkmaz", "Avcı", "Sarı", "Taş",
         "Bozkurt", "Erdem", "Keskin", "Uçar", "Gök", "Altın", "Karaca", "Duman", "Ateş", "Sezer"]

satirlar = ["numara;ad;soyad;dersler"]
for i in range(1, 41):
    dersler = []
    if i <= 30:
        dersler.append("BLM4021")
    if i >= 21:
        dersler.append("BLM3011")
    satirlar.append(f"990110{i:02d};{AD[i - 1]};{SOYAD[i - 1]};{'|'.join(dersler)}")
yol = Path(__file__).parent / "sentetik_ogrenciler.csv"
yol.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
(Path(__file__).parent / "sentetik_dersler.csv").write_text(
    "kod;ad\nBLM4021;Gömülü Sistemler\nBLM3011;Mikroişlemciler\n", encoding="utf-8")
print("yazıldı:", yol)
