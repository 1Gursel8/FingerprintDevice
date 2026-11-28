// rastgele.h — küçük, platformdan bağımsız rastgele sayı üreteci (xorshift32).
// Aynı tohum her platformda (ESP32 ve Mac) aynı diziyi verir; testler tekrarlanabilir olur.
// ESP32'de tohum esp_random() ile verilir.
#pragma once
#include <cstdint>

namespace cekirdek {

class Rastgele {
public:
    // Tohum karıştırılır (splitmix32): küçük/ardışık tohumlar da birbirinden bağımsız diziler verir
    explicit Rastgele(uint32_t tohum = 2463534242u) {
        uint32_t z = tohum + 0x9E3779B9u;
        z = (z ^ (z >> 16)) * 0x85EBCA6Bu;
        z = (z ^ (z >> 13)) * 0xC2B2AE35u;
        z ^= z >> 16;
        durum_ = z ? z : 2463534242u;
    }

    // Sonraki 32 bit sayı
    uint32_t sonraki() {
        uint32_t x = durum_;
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        durum_ = x;
        return x;
    }

    // [0, n) aralığında tam sayı (n > 0)
    uint32_t aralik(uint32_t n) { return sonraki() % n; }

    // [0, 1) aralığında ondalık sayı
    double ondalik() { return (sonraki() >> 8) / 16777216.0; }

private:
    uint32_t durum_;
};

}  // namespace cekirdek
