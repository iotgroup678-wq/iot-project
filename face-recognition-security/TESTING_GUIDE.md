# Face Recognition Security System - Testing Guide

This guide will help you test your complete face recognition home security system on Raspberry Pi 4.

## 1. Prerequisites
- Hardware connected (IR sensor, buzzer, actuator, camera)
- All Python dependencies installed (see `requirements.txt`)
- Virtual environment activated (if used)

## 2. Hardware Test
Test each hardware component:
```bash
python scripts/test_hardware.py
```
- Motion sensor: Move in front of the sensor, check detection messages
- Buzzer: Should sound for 2 seconds
- Actuator: Should unlock and lock

## 3. Camera Test
Check if USB camera is working:
```bash
python -c "import cv2; cap = cv2.VideoCapture(0); ret, frame = cap.read(); print('Camera working' if ret else 'Camera not detected'); cap.release()"
```
- Output should be 'Camera working' if USB camera is detected

## 4. Add User and Capture Images
Add a new user and capture training images:
```bash
python scripts/capture_images.py <username>
```
- Press SPACE to capture, ESC to cancel
- Capture at least 30 images per user

## 5. Train Face Recognition Model
Train the model with captured images:
```bash
python scripts/train_model.py
```
- Check for `models/encodings.npz` file

## 6. Test Face Recognition Engine
Test if known faces are loaded:
```bash
python -c "import numpy as np; data = np.load('models/encodings.npz'); print(f'Loaded {len(set(data[\'names\']) )} users')"
```
- Output should show number of unique users loaded

## 7. Run the Application
Start the Flask web server:
```bash
./run.sh
```
- Access the web interface at `http://<raspberry-pi-ip>:5000`

## 8. Web Interface Test
- Dashboard: Check system status and logs
- Users: Add/delete users
- Live Feed: View camera stream and face recognition results

## 9. Full System Test
1. Approach the door (IR sensor triggers)
2. Face recognition activates
3. Authorized user: Door unlocks
4. Unknown user: Buzzer sounds after 3 failed attempts
5. Check logs and statistics on dashboard

## 10. Troubleshooting
- If any errors occur, check terminal output and logs
- Ensure all dependencies are installed
- Reboot Raspberry Pi if hardware is not detected
- For slow recognition, use 'hog' detection method and lower camera resolution

---
**For further help, check the README.md or contact your project maintainer.**
