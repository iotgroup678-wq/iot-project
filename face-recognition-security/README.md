# Face Recognition Home Security System
IoT-based home security system using Raspberry Pi 4, camera, IR sensor, buzzer, and actuator.

## Hardware Requirements
- Raspberry Pi 4 Model B
- Pi Camera Module / USB Webcam
- IR Sensor Module
- Buzzer
- Actuator (Servo Motor or Solenoid Lock)
- Jumper wires
- Breadboard (optional)

## GPIO Connections
| Component | GPIO Pin (BCM) | Physical Pin |
|-----------|----------------|--------------|
| IR Sensor | GPIO 17        | Pin 11       |
| Buzzer    | GPIO 27        | Pin 13       |
| Actuator  | GPIO 22        | Pin 15       |

## Installation
1. Clone or copy this project to your Raspberry Pi
2. Run setup script:
   ```bash
   chmod +x setup.sh run.sh
   ./setup.sh
   ```

## Usage
### 1. Add New User
   ```bash
   python3 scripts/capture_images.py john
   ```
   Follow on-screen instructions to capture 30 images.
### 2. Train Model
   ```bash
   python3 scripts/train_model.py
   ```
### 3. Test Hardware (Optional)
   ```bash
   python3 scripts/test_hardware.py
   ```
### 4. Run Application
   ```bash
   ./run.sh
   ```
   Access web interface at: `http://<raspberry-pi-ip>:5000`

## Features
- Real-time face recognition
- Automatic door unlock for authorized users
- 3-attempt buzzer alarm for unknown persons
- Live camera feed
- Web-based user management
- Access logging and statistics

## Project Structure
See file directory section above for complete structure.

## Configuration
Edit `app/config.py` to customize:
- GPIO pins
- Recognition tolerance
- Security settings
- Camera parameters

## Troubleshooting
**Camera not working:**
Check if USB camera is working:
```bash
python -c "import cv2; cap = cv2.VideoCapture(0); ret, frame = cap.read(); print('Camera working' if ret else 'Camera not detected'); cap.release()"
```
- Output should be 'Camera working' if USB camera is detected
- Limit training images to 20-30 per user

## License
MIT License
