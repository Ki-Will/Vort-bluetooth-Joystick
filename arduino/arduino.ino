#include <SoftwareSerial.h>

// Connect HC-05 TX -> Arduino pin 10 (RX)
// Connect HC-05 RX -> Arduino pin 11 (TX) through a voltage divider
SoftwareSerial bt(10, 11); // RX, TX

void setup() {
  // Initialize serial for communication with PC
  Serial.begin(9600);
  // Initialize serial for communication with Bluetooth module
  bt.begin(9600);

  Serial.println("🔥 Bluetooth Serial Ready!");
  Serial.println("👉 Pair with 'HC-05' (PIN: 1234 or 0000)");
  Serial.println("Once connected, type in Serial Monitor or Bluetooth Terminal.");
}

void loop() {
  // Forward data from Serial Monitor to Bluetooth
  if (Serial.available()) {
    char data = Serial.read();
    bt.write(data);
  }

  // Forward data from Bluetooth to Serial Monitor
  if (bt.available()) {
    char data = bt.read();
    Serial.write(data);
  }
}
