# Smart Car Parking System

This project is a fully offline, local Smart Car Parking System utilizing an Arduino Uno for sensor/actuator management, an ESP32-CAM for capturing license plates, and a Python Flask backend for UI dashboarding and EasyOCR processing.

## Project Structure
- `python_backend/`: Contains the Flask server, SQLite schema, HTML/JS/CSS frontend dashboard.
- `arduino_controller/`: Contains the `arduino_controller.ino` sketch for the Arduino Uno.
- `esp32cam_controller/`: Contains the `esp32cam_controller.ino` sketch for the ESP32-CAM.

## Hardware Setup
1. **Arduino Uno (COM4)**:
   - ENTRY IR Sensor: Digital Pin 2
   - EXIT IR Sensor: Digital Pin 3
   - SLOT 1 IR Sensor: Digital Pin 4
   - SLOT 2 IR Sensor: Digital Pin 5
   - SLOT 3 IR Sensor: Digital Pin 6
   - SLOT 4 IR Sensor: Digital Pin 7
   - SLOT 1 LED (Red): Digital Pin 8
   - SLOT 2 LED (Red): Digital Pin 9
   - SLOT 3 LED (Red): Digital Pin 10
   - SLOT 4 LED (Red): Digital Pin 11
   - Gate Servo: Digital Pin 12
2. **ESP32-CAM (COM3)**:
   - Ensure you select the "AI Thinker ESP32-CAM" board in the Arduino IDE.

## Software Setup
1. Upload the `arduino_controller.ino` script to the Arduino Uno on COM4.
2. Upload the `esp32cam_controller.ino` script to the ESP32-CAM on COM3.
3. On your laptop, open a command prompt or PowerShell and navigate to the `python_backend` folder.
   ```bash
   cd path\to\SmartParkingSystem\python_backend
   ```
4. Install the required Python libraries. It is highly recommended to use a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   
   pip install -r requirements.txt
   ```
5. Run the web application:
   ```bash
   python app.py
   ```
6. Open your browser and navigate to `http://localhost:5000` to view the dashboard.

## Dashboard Usage
- The system defaults to dark mode per design but forced a customized Light Mode (with modern glassmorphism).
- Use the **Language Button** at the bottom left to toggle between English (US) and Kurdish (Sorani).
- You can manage registered cars in the "Manage Cars" section. Add sample plates like `22 C 79770`.
- Look at the "Payments" tab to mark bills as Paid.
- The system automatically bills registered cars $0.10 per minute parked when they exit the parking lot.

## Offline Capabilities
This system operates entirely locally over Serial COM cables for maximum stability and no reliance on internet APIs or local WiFi hotspots. OCR processing happens on the laptop's CPU.
