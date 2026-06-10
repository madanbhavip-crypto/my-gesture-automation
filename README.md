# AI-Powered Gesture Automation Engine

An intelligent, low-latency control system that uses Computer Vision AI to track hand geometry and dynamically control hardware brightness via an ESP32 microcontroller using Serial PWM.

## 🚀 Features
- **Computer Vision Pipeline:** Leverages Google MediaPipe to track 21 hand landmarks in real time.
- **Predictive AI Safety Layer:** Monitors the velocity of hand movements to trigger an emergency shutdown if sudden, erratic movements are detected.
- **Dynamic Diagnostics HUD:** Renders a real-time slider and live telemetry logs directly onto the camera feed.
- **Hardware PWM Integration:** Translates spatial pixel data smoothly into 8-bit payloads (0-255) sent over USB-Serial to adjust LED intensity.

## 🛠️ Hardware Requirements
- ESP32 Development Board
- LED and a $220\Omega$ resistor
- USB Data Cable (Ensure it supports data transfer, not just charging)

## 📦 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git](https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git)
   cd my-gesture-automation