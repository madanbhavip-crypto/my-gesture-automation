// Define PWM properties for ESP32 Core v3.0+
const int ledPin = 4;       // Your LED resistor is on D4
const int freq = 5000;      // 5000 Hz
const int resolution = 8;   // 8-bit resolution (0-255 values)

void setup() {
  Serial.begin(115200);
  
  // The new ESP32 way: It does setup and attach all in one line!
  ledcAttach(ledPin, freq, resolution);
  
  ledcWrite(ledPin, 0); // Start with LED completely off
}

void loop() {
  if (Serial.available() > 0) {
    // Read the incoming brightness value integer (0 to 255)
    int brightness = Serial.parseInt();
    
    // Discard any leftover newline characters
    while(Serial.available() > 0 && Serial.peek() == '\n') {
      Serial.read();
    }

    // Constrain the value for safety and write to PWM
    brightness = constrain(brightness, 0, 255);
    ledcWrite(ledPin, brightness); // The new function writes directly to the pin
  }
}