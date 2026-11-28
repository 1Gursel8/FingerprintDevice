// 01_blink — ESP32 kartı ve USB yüklemesi çalışıyor mu? (D01)
// Kart üzerindeki mavi LED (GPIO2) 500 ms aralıkla yanıp söner, seri porta sayaç yazılır.
#include <Arduino.h>

void setup() {
    Serial.begin(115200);
    pinMode(2, OUTPUT);  // yalnız bu test programında: kart LED'i
}

void loop() {
    static int sayac = 0;
    digitalWrite(2, !digitalRead(2));
    Serial.printf("blink %d\n", sayac++);
    delay(500);
}
