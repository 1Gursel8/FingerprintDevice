// config.h — pinler ve sabitler.
// Pin tablosu ve devre şeması: Devre/DEVRE.md (bağlantı değişirse ikisi birlikte güncellenir).
#pragma once

// ---- Pinler (Devre/DEVRE.md §1) ----
#define PIN_FP_RX        16   // ESP32 RX2  <- AS608 TX
#define PIN_FP_TX        17   // ESP32 TX2  -> AS608 RX
#define PIN_FP_TOUCH     27   // AS608 TOUCH/WAK (INPUT_PULLDOWN)
#define FP_BAUD          57600
#define FP_TOUCH_AKTIF_SEVIYE LOW // 30.11.2026 ölçümü: parmak varken 0, yokken 1 (AS608, T-OUT)
#define FP_TOUCH_VAR     0    // 0: parmak 100 ms'de bir getImage() ile algılanır (gerçek devrede kullanılan ayar);
                              // 1: T-OUT pini kullanılır (seviye yukarıdaki FP_TOUCH_AKTIF_SEVIYE)

#define PIN_I2C_SDA      21
#define PIN_I2C_SCL      22
#define OLED_ADRES       0x3C // I2C taramasında 0x3D çıkarsa değiştir
#define RTC_ADRES        0x68 // (kart üzerindeki EEPROM 0x57 — kullanılmıyor)

#define PIN_LED_R        25
#define PIN_LED_G        26
#define PIN_LED_B        32

#define PIN_BUZZER       13
#define BUZZER_AKTIF_SEVIYE HIGH // Robotistan modülü HIGH ile öter; muadilde ölçülerek değiştir

#define PIN_BTN1         14   // isteğe bağlı, devrede yok: INPUT_PULLUP, basınca LOW (cihaz bilgisi)
#define PIN_BTN2         33   // isteğe bağlı, devrede yok: INPUT_PULLUP, basınca LOW (kayıtta: öğrenciyi atla)

// GPIO 5, 18, 19, 23 boş bırakılır (ileride SD kart için)

// ---- LED PWM (Arduino-ESP32 2.0.17 API: ledcSetup / ledcAttachPin) ----
#define LEDC_KANAL_R     0
#define LEDC_KANAL_G     1
#define LEDC_KANAL_B     2
#define LEDC_FREKANS     5000
#define LEDC_BIT         8

// ---- Wi-Fi erişim noktası ----
#define WIFI_AD          "Yoklama-D1"
#define WIFI_SIFRE       "yoklama123"   // cihazın açtığı ağın şifresi; değişirse programı karta yeniden yükleyin
