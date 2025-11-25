# 🚀 Quick Start Guide - Enhanced Face Recognition System

## ⚡ 30-Second Setup

```bash
# 1. Setup (one-time)
chmod +x setup.sh run.sh
./setup.sh

# 2. Start system
./run.sh

# 3. Open browser
# http://localhost:5000 (local)
# http://<raspberry-pi-ip>:5000 (remote)
```

## 👤 Add First User

1. Click **Users** → **➕ Add User**
2. Enter name (e.g., "alice")
3. Click **Create User**
4. Run command shown on screen:
   ```bash
   python scripts/capture_images.py alice
   ```
5. Press **SPACE** to capture (30+ times)
6. Press **ESC** when done
7. **Auto-training happens automatically!**
8. User is ready to use

## ✨ New Features

### 1️⃣ Auto-Training
✅ Model trains automatically when users created  
✅ No manual training needed  
✅ Background process (non-blocking)  

### 2️⃣ Motion-Only Recognition
✅ Recognition only when motion detected  
✅ GPIO17 motion sensor triggers detection  
✅ Energy efficient (no false triggers)  

### 3️⃣ Differential Buzzer
✅ **Known User**: Single 0.5-second beep 🔵  
✅ **Unknown User**: 10-second continuous buzz 🔴  

### 4️⃣ Real-Time Logging
✅ Every detection logged with timestamp  
✅ Confidence scores tracked (0-100%)  
✅ User statistics auto-updated  

### 5️⃣ Enhanced Dashboard
✅ Real-time log updates (3-second refresh)  
✅ Toast notifications for each detection  
✅ Live system status indicator  
✅ User management with card & table views  

---

## 🎯 Hardware Setup

### GPIO Connections (Required)
```
Raspberry Pi GPIO
├── GPIO 17 → Motion Sensor (INPUT)
├── GPIO 27 → Buzzer (OUTPUT)
└── GPIO 22 → Door Lock (OUTPUT)
```

### Test Hardware
```bash
python scripts/test_hardware.py
```

---

## 📊 Dashboard Overview

### Dashboard (Home Page)
- **System Status**: Green pulsing dot = Active
- **Real-Time Logs**: Updates every 3 seconds
- **Notifications**: Green (granted), Red (denied)
- **Statistics**: Users, attempts, granted count

### Users Page
- **Card View**: Visual user cards (default)
- **Table View**: Traditional table format
- **Add/Delete Users**: Quick management
- **View Toggle**: Save preference locally

### Add User Page
- **Progress Bar**: Shows user creation status
- **Auto-Capture Help**: Displays terminal command
- **Auto-Training Info**: Explains automatic training

### Live Feed
- **Real-Time Video**: 30 FPS camera stream
- **Face Detection**: Green boxes for known faces
- **Confidence Display**: Shows match percentage

---

## 🔑 Key Commands

### Basic Operations
```bash
# Start system
./run.sh

# Test hardware
python scripts/test_hardware.py

# Add user and capture images
python scripts/capture_images.py <username>

# Manual model training (if needed)
python scripts/train_model.py

# Check loaded users
python -c "import numpy as np; data = np.load('models/encodings.npz'); print(list(data['names']))"
```

### Database & Logging
```bash
# View access logs
python -c "
from app.database import AccessLog
from app import app
with app.app_context():
    logs = AccessLog.query.order_by(AccessLog.timestamp.desc()).limit(10).all()
    for log in logs: print(f\"{log.timestamp} - {log.user_name}: {log.status}\")
"

# Export logs as JSON
python -c "
import json
from app.database import AccessLog
from app import app
with app.app_context():
    logs = [log.to_dict() for log in AccessLog.query.all()]
    with open('logs.json', 'w') as f: json.dump(logs, f, indent=2, default=str)
    print(f'Exported {len(logs)} logs')
"

# Check user statistics
python -c "
from app.database import User
from app import app
with app.app_context():
    for user in User.query.all():
        print(f\"{user.name}: {user.access_count} accesses (Last: {user.last_access})\")
"
```

---

## ⚙️ Configuration

Edit `app/config.py` to adjust:

```python
# GPIO Pins
MOTION_SENSOR_PIN = 17      # Motion detection
BUZZER_PIN = 27             # Sound alert
ACTUATOR_PIN = 22           # Door lock

# Alert Duration
BUZZER_UNKNOWN_DURATION = 10    # 10 seconds for unknown users

# Recognition Settings
RECOGNITION_TOLERANCE = 0.6    # Lower = stricter, Higher = looser
LOCK_DURATION = 5              # Seconds door stays unlocked

# Camera
CAMERA_WIDTH = 640             # Pixels
CAMERA_HEIGHT = 480            # Pixels
CAMERA_FPS = 30                # Frames per second
```

---

## 🧪 Quick Test Scenarios

### Test 1: Motion Detection
1. Start system: `./run.sh`
2. Stand still → No recognition
3. Move → Recognition activates ✅

### Test 2: Known User
1. Add yourself as user
2. Capture 30+ images
3. Approach camera
4. Hear single beep ✅
5. See GRANTED in dashboard ✅

### Test 3: Unknown User
1. Unknown person approaches
2. Hear 10-second continuous buzzer ✅
3. See DENIED in dashboard ✅

### Test 4: Real-Time Logs
1. Open dashboard
2. Enable auto-refresh toggle
3. Trigger recognitions
4. Logs update within 3 seconds ✅

---

## 🐛 Troubleshooting

### Recognition Not Working
```bash
# Check motion sensor
python -c "import RPi.GPIO as GPIO; GPIO.setmode(GPIO.BCM); GPIO.setup(17, GPIO.IN); print('Motion' if GPIO.input(17) else 'No motion')"

# Check camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'FAILED'); cap.release()"

# Check model
ls models/encodings.npz
```

### Buzzer Not Working
```bash
# Test directly
python -c "import RPi.GPIO as GPIO, time; GPIO.setmode(GPIO.BCM); GPIO.setup(27, GPIO.OUT); GPIO.output(27, 1); time.sleep(1); GPIO.output(27, 0)"
```

### Dashboard Not Loading
- Check Flask running: `ps aux | grep app.main`
- Check port: `netstat -tulpn | grep 5000`
- Reload page: **Ctrl+F5**

---

## 📱 Mobile Access

From phone on same network:
```
http://<raspberry-pi-ip>:5000
```

Get IP:
```bash
hostname -I
```

---

## 🔒 System Status

### Real-Time Status Indicators
- **🟢 Green dot + "System Active"**: Normal operation
- **⏸️ Grayed out**: Recognition disabled (toggle to enable)
- **🔴 Red**: Error state (check terminal)

### What Gets Logged
Every detection is recorded:
- ✅ **GRANTED**: Known user, confidence > 40%
- ✅ **DENIED**: Unknown user or low confidence
- ✅ Timestamp: Exact date/time
- ✅ Confidence: Match percentage

---

## 🎨 Web Interface Navigation

```
Home/Dashboard
  ├── System Status (toggle recognition)
  ├── Statistics (users, attempts)
  └── Real-Time Logs (auto-refreshes)

Users
  ├── Card View (visual cards)
  ├── Table View (data table)
  └── ➕ Add User
  
Live Feed
  └── Real-time camera stream

Mobile
  ├── Responsive design
  ├── All features work
  └── Touch-friendly buttons
```

---

## 💡 Tips & Tricks

### Better Recognition
- Capture images from different angles
- Include various lighting conditions
- Keep face ~40cm from camera
- Capture 30-50 images per user

### Faster Processing
- Reduce resolution: 320x240
- Lower FPS: 15 instead of 30
- Increase cooldown: 5 seconds

### Better Accuracy
- Remove glasses/hat variation
- Consistent background lighting
- Good camera position
- Regular model retraining with new images

---

## 📞 Support

### Documentation Files
- `README_ENHANCED.md` - Full feature documentation
- `TESTING_GUIDE_ENHANCED.md` - Complete testing guide
- `FEATURES_IMPLEMENTED.md` - Technical implementation details
- `VALIDATION_REPORT.md` - Feature validation report

### Common Issues
1. **GPIO Already in Use**: `pkill -f python` then restart
2. **Camera Not Found**: Check USB, try different port
3. **No Recognition**: Verify model trained (ls models/encodings.npz)
4. **Dashboard Offline**: Restart Flask (./run.sh)

---

## ✅ Success Checklist

After setup, verify:
- [ ] System starts without errors
- [ ] Can access dashboard at http://localhost:5000
- [ ] Can add new user
- [ ] Can capture images
- [ ] Model auto-trains
- [ ] Recognition works for known user (single beep)
- [ ] Unknown face triggers alarm (10-second buzz)
- [ ] Logs appear in dashboard
- [ ] Real-time updates working
- [ ] Mobile access working

---

## 🎯 Next Steps

1. **Add More Users**
   - Go to Users → Add User
   - Enter name and create
   - Capture images
   - Auto-train

2. **Test Full System**
   - Follow test scenarios above
   - Check hardware works
   - Verify logging

3. **Customize Configuration**
   - Edit `app/config.py`
   - Adjust GPIO pins if needed
   - Change recognition tolerance
   - Modify alert durations

4. **Monitor & Maintain**
   - Check logs regularly
   - Re-capture images for better accuracy
   - Monitor system performance

---

**Version**: 2.0 Enhanced  
**Last Updated**: 2024  
**Status**: ✅ Production Ready  

For detailed information, see the full documentation files in the project root.
