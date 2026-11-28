// disk_depo.cpp — std::filesystem ile dosya işlemleri; üst klasörler gerektiğinde oluşturulur.
#include "disk_depo.h"
#include <filesystem>
#include <fstream>
#include <sstream>

namespace fs = std::filesystem;

DiskDepo::DiskDepo(const std::string& kok) : kok_(kok) {
    if (!kok_.empty() && kok_.back() == '/') kok_.pop_back();
    fs::create_directories(kok_);
}

bool DiskDepo::var(const std::string& yol) { return fs::exists(tam(yol)); }

bool DiskDepo::oku(const std::string& yol, std::string& icerik) {
    std::ifstream f(tam(yol), std::ios::binary);
    if (!f) return false;
    std::stringstream ss;
    ss << f.rdbuf();
    icerik = ss.str();
    return true;
}

bool DiskDepo::yaz(const std::string& yol, const std::string& icerik) {
    fs::create_directories(fs::path(tam(yol)).parent_path());
    std::ofstream f(tam(yol), std::ios::binary | std::ios::trunc);
    f << icerik;
    return (bool)f;
}

bool DiskDepo::ekle(const std::string& yol, const std::string& satir) {
    fs::create_directories(fs::path(tam(yol)).parent_path());
    std::ofstream f(tam(yol), std::ios::binary | std::ios::app);
    f << satir;
    return (bool)f;
}

bool DiskDepo::sil(const std::string& yol) { return fs::remove(tam(yol)); }

std::vector<std::string> DiskDepo::listele(const std::string& klasor) {
    std::vector<std::string> adlar;
    std::error_code ec;
    for (auto& g : fs::directory_iterator(tam(klasor), ec))
        if (g.is_regular_file()) adlar.push_back(g.path().filename().string());
    return adlar;
}
