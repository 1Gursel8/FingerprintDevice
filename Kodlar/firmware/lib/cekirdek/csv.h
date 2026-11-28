// csv.h — ';' ayırıcılı, UTF-8, '\n' satır sonlu basit CSV okuma/yazma.
// İlk satır başlıktır. Alanlarda ';' ve satır sonu bulunmaz (girişte temizlenir).
#pragma once
#include <string>
#include <vector>

namespace cekirdek {

using Satir = std::vector<std::string>;

Satir alanlaraBol(const std::string& satir, char ayrac = ';');
std::string alanlariBirlestir(const Satir& alanlar, char ayrac = ';');

// Dosya içeriğini satırlara böler (başlık dahil; boş satırlar ve '\r' atılır)
std::vector<Satir> csvCoz(const std::string& icerik);
// Satırları (başlık dahil) dosya içeriğine çevirir
std::string csvYaz(const std::vector<Satir>& satirlar);

// Kullanıcı metnindeki ';', '\n', '\r' karakterlerini temizler
std::string alanTemizle(const std::string& s);

}  // namespace cekirdek
