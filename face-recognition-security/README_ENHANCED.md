# 🔒 Face Recognition Home Security System
*Advanced IoT-based home security with AI-powered face recognition on Raspberry Pi 4*

## ✨ Features

### Core Functionality
- ✅ **Real-time Face Recognition** - OpenCV-based detection with confident matching
- ✅ **Motion-Triggered Recognition** - Only processes when motion detected (energy efficient)
- ✅ **Automatic Door Control** - Unlocks for authorized users, stays locked for unknown faces
- ✅ **Intelligent Alerts**:
  - 🔵 Single beep buzzer for recognized/authorized users
  - 🔴 Continuous 10-second buzzer for unknown persons
- ✅ **Web Dashboard** - Real-time access logs, user management, system control
- ✅ **Auto-Training** - Automatically trains model when users are created
- ✅ **Access Logging** - Complete audit trail with timestamps and confidence scores
- ✅ **Live Video Feed** - Stream camera with real-time face detection overlay

### Hardware Integration
- GPIO-based motion sensor control (GPIO17)
- Buzzer output with differential alerts (GPIO27)
- Door actuator/lock control (GPIO22)
- USB camera integration
- Raspberry Pi 4 optimized

### Web Interface
- 📊 **Dashboard** - System status, real-time logs, statistics
- 👥 **User Management** - Add/delete/view authorized users
- 📹 **Live Feed** - Real-time camera stream with detection
- 🎯 **Card & Table Views** - Flexible user viewing options
- 📱 **Responsive Design** - Works on desktop and mobile

## Hardware Requirements

### Components
| Component | Specification | Purpose |
|-----------|---------------|---------|
| Raspberry Pi 4 | Model B, 2GB+ RAM | Main processor |
| USB Camera | 1080p recommended | Face capture and recognition |
| Motion Sensor | PIR sensor module | Motion detection trigger |
| Buzzer | 5V piezo or electromagnetic | Audio alerts |
| Door Lock | Solenoid or servo | Door control |
| Power Supply | 5V 3A+ | Raspberry Pi & peripherals |

### GPIO Connections
| Component | GPIO Pin (BCM) | Physical Pin | Direction |
|-----------|----------------|--------------|-----------|
| Motion Sensor | GPIO 17 | Pin 11 | INPUT |
| Buzzer | GPIO 27 | Pin 13 | OUTPUT |
| Door Actuator | GPIO 22 | Pin 15 | OUTPUT |

### Wiring Diagram
```
Raspberry Pi GPIO Header:
┌─────────────────────────────────┐
│ 3V3  [1][2] 5V                  │
│ GPIO2(SDA) [3][4] 5V            │
│ GPIO3(SCL) [5][6] GND           │
│ GPIO4 [7][8] GPIO14(TX)         │
│ GND [9][10] GPIO15(RX)          │
│ GPIO17(MOTION) [11][12] GPIO18  │
│ GPIO27(BUZZER) [13][14] GND     │
│ GPIO22(LOCK) [15][16] GPIO23    │
│ ...                             │
└─────────────────────────────────┘

Motion Sensor: VCC → 5V, GND → GND, OUT → GPIO17
Buzzer: + → GPIO27, - → GND
Door Lock: + → GPIO22, - → GND (via relay if >5V)
```

## Installation

### Prerequisites
- Raspberry Pi 4 Model B with Raspberry Pi OS (32-bit or 64-bit)
- SSH or terminal access
- Python 3.8+
- Internet connection for package installation

### Quick Start

1. **Clone the Repository**
```bash
cd /home/your_username
git clone https://github.com/yourusername/face-recognition-security.git
cd face-recognition-security
```

2. **Run Setup Script**
```bash
chmod +x setup.sh run.sh
./setup.sh
```
The setup script will:
- Create Python virtual environment
- Install all dependencies
- Create necessary directories
- Initialize the database

3. **Start Application**
```bash
./run.sh
```
Access the web interface at: `http://<raspberry-pi-ip>:5000`

### Manual Installation (if setup script fails)

```bash
# Create virtual environment
python3 -m venv myenv
source myenv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from app import app, db; app.app_context().push(); db.create_all()"

# Run application
python3 -m app.main
```

## Usage Guide

### 1️⃣ Add a New User

#### Via Web Interface (Easiest)
1. Navigate to `http://<raspberry-pi-ip>:5000`
2. Go to **Users** page
3. Click **➕ Add User**
4. Enter username and click **Create User**
5. Copy the displayed command

#### Via Terminal
```bash
# User directory automatically created through web interface
# Then capture images:
python scripts/capture_images.py john
```

### 2️⃣ Capture Face Images
```bash
python scripts/capture_images.py <username>
```
- Position face 30-40 cm from camera
- Press **SPACE** to capture (aim for 30+ images from different angles)
- Press **ESC** when finished
- Images saved to `dataset/<username>/`

### 3️⃣ Train Face Recognition Model
The model **trains automatically** when:
- A new user is created via web interface
- You can also manually train:
```bash
python scripts/train_model.py
```
Model file: `models/encodings.npz`

### 4️⃣ Run the System
```bash
./run.sh
```
Components that start:
- Flask web server (port 5000)
- Recognition thread (background)
- Hardware monitoring (GPIO)
- Database logging

### 5️⃣ Test Hardware (Optional)
```bash
python scripts/test_hardware.py
```
Tests:
- Motion sensor detection
- Buzzer functionality
- Door lock actuator

## Web Dashboard Guide

### 🏠 Dashboard Page
**Features:**
- System status indicator (pulsing green dot = active)
- Recognition toggle (enable/disable)
- Auto-refresh toggle (3-second interval)
- Real-time access logs (up to 50 entries)
- Toast notifications for each detection

**Log Columns:**
| Column | Description |
|--------|-------------|
| Timestamp | Date and time of detection |
| User | Name of recognized user or "Unknown" |
| Status | GRANTED (known) or DENIED (unknown) |
| Confidence | Match confidence percentage (0-100%) |

### 👥 Users Page
**Two View Modes:**
1. **Card View** (Default) - Visual cards showing user details
2. **Table View** - Traditional data table

**Information Shown:**
- Registration date
- Last access time
- Total access count
- Delete button (with confirmation)

### ➕ Add User Page
**Workflow:**
1. Enter username
2. Click "Create User"
3. View progress indicator
4. Get terminal command for image capture
5. Follow on-screen instructions

**Automatic Features:**
- User directory creation
- Model auto-training after image capture
- Ready-to-use template

### 📹 Live Feed Page
**Shows:**
- Real-time camera stream (30 FPS)
- Live face detection boxes (green for recognized, red for unknown)
- Confidence percentage overlay
- Current system status

## Configuration

### Edit Settings in `app/config.py`

#### GPIO Configuration
```python
MOTION_SENSOR_PIN = 17          # Motion sensor input
BUZZER_PIN = 27                 # Buzzer output
ACTUATOR_PIN = 22               # Door lock output
BUZZER_UNKNOWN_DURATION = 10    # Continuous buzzer for unknown (seconds)
```

#### Recognition Settings
```python
RECOGNITION_TOLERANCE = 0.6     # Face match threshold (0-1, lower = stricter)
LOCK_DURATION = 5               # How long door stays unlocked (seconds)
FAILED_ATTEMPT_LIMIT = 3        # Failed attempts before alarm
```

#### Camera Settings
```python
CAMERA_WIDTH = 640              # Camera resolution width
CAMERA_HEIGHT = 480             # Camera resolution height
CAMERA_FPS = 30                 # Frames per second
```

#### Flask Settings
```python
FLASK_HOST = '0.0.0.0'          # Listen on all interfaces
FLASK_PORT = 5000               # Web server port
DEBUG = False                   # Debug mode (don't enable on production)
```

## System Architecture

### Components

1. **Flask Web Server** (`app/main.py`)
   - HTTP routes for dashboard, users, video feed
   - API endpoints for real-time updates
   - Template rendering

2. **Recognition Engine** (`app/face_recognition_engine.py`)
   - OpenCV Haar Cascade face detection
   - Mean Squared Error (MSE) matching
   - Confidence scoring

3. **Hardware Controller** (`app/hardware_controller.py`)
   - GPIO pin management
   - Motion sensor polling
   - Buzzer control (differential alerts)
   - Door lock actuation

4. **Database** (`app/database.py`)
   - User registration tracking
   - Access logging
   - Statistics and audit trail

5. **Background Thread** (in `main.py`)
   - Runs face recognition continuously
   - Monitors motion sensor
   - Triggers alerts and logging
   - App context management for database

### Data Flow
```
Motion Detected (GPIO17)
    ↓
Capture Frame from Camera
    ↓
Face Detection (Haar Cascade)
    ↓
Face Matching (MSE Comparison)
    ↓
If Confidence > 0.4 (Known User)
    ├→ Single Beep Buzzer
    ├→ Unlock Door (5 seconds)
    ├→ Log "GRANTED"
    └→ Update User Last Access
    
If No Match (Unknown User)
    ├→ Continuous Buzzer (10 seconds)
    ├→ Log "DENIED"
    └→ Keep Door Locked
```

## Testing

Comprehensive testing guide: See `TESTING_GUIDE_ENHANCED.md`

### Quick Test Checklist
```bash
# 1. Hardware test
python scripts/test_hardware.py

# 2. Camera test
python -c "import cv2; cap = cv2.VideoCapture(0); print('✓ OK' if cap.isOpened() else '✗ FAILED'); cap.release()"

# 3. Add test user
python scripts/capture_images.py testuser

# 4. Train model
python scripts/train_model.py

# 5. Start system
./run.sh

# 6. Access dashboard
# Open browser to http://localhost:5000
```

## Troubleshooting

### 🔧 Common Issues

**Motion Sensor Not Working**
- Check GPIO17 physical connection
- Test with: `python -c "import RPi.GPIO as GPIO; GPIO.setmode(GPIO.BCM); GPIO.setup(17, GPIO.IN); print(GPIO.input(17))"`
- Verify sensor power supply (5V)

**Buzzer Not Sounding**
- Check GPIO27 connection
- Test: `python -c "import RPi.GPIO as GPIO, time; GPIO.setmode(GPIO.BCM); GPIO.setup(27, GPIO.OUT); GPIO.output(27, 1); time.sleep(0.5); GPIO.output(27, 0)"`
- Verify buzzer polarity (+/-)

**Camera Not Working**
- Check USB connection
- Test: `python -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'FAILED'); cap.release()"`
- Try different USB port
- Check camera permissions

**Recognition Not Working**
- Verify `models/encodings.npz` exists: `ls models/encodings.npz`
- Check users captured: `python -c "import numpy as np; data = np.load('models/encodings.npz'); print(list(data['names']))"`
- Retrain model: `python scripts/train_model.py`
- Restart app: `./run.sh`

**Dashboard Not Loading**
- Check Flask running: Look for port 5000 in terminal
- Verify IP address: `hostname -I`
- Clear browser cache (Ctrl+Shift+R)
- Check firewall: Allow port 5000

**Database Errors**
- Initialize fresh: `rm face_recognition.db && python -c "from app import app, db; app.app_context().push(); db.create_all()"`
- Check directory permissions: `ls -la` on project directory

## Advanced Configuration

### Change Recognition Tolerance
Edit `app/config.py`:
```python
RECOGNITION_TOLERANCE = 0.5  # Stricter (fewer false positives)
RECOGNITION_TOLERANCE = 0.8  # Looser (fewer false negatives)
```

### Adjust Camera Resolution
Lower for faster processing on slower systems:
```python
CAMERA_WIDTH = 320
CAMERA_HEIGHT = 240
```

### Change Buzzer Duration
Edit `app/config.py`:
```python
BUZZER_UNKNOWN_DURATION = 20  # Longer alarm for unknown users
```

### Modify Door Lock Duration
```python
LOCK_DURATION = 10  # Door stays open longer
```

## Performance Tips

1. **Fast Face Recognition**
   - Keep training dataset to 30-50 images per user
   - Use consistent lighting when capturing
   - Ensure face fills 50-75% of frame

2. **Reduce CPU Load**
   - Lower camera resolution to 320x240
   - Reduce FPS to 15
   - Increase recognition cooldown to 5 seconds

3. **Improve Accuracy**
   - Capture images from multiple angles
   - Include various lighting conditions
   - Include different expressions
   - Retrain model after new images

## Security Considerations

⚠️ **Important**: This is a hobby/educational project. For production use:
- Add password protection to web interface
- Implement HTTPS/SSL
- Use stronger face recognition (dlib/face_recognition module)
- Add backup power supply
- Implement tamper alerts
- Keep software updated

## Dependencies

See `requirements.txt`:
- **opencv-python** - Computer vision
- **numpy** - Numerical computing
- **Flask** - Web framework
- **Flask-SQLAlchemy** - Database ORM
- **RPi.GPIO** - GPIO control
- **gpiozero** - GPIO utilities

## Project Structure
```
face-recognition-security/
├── README.md
├── SETUP_COMPLETE.md
├── TESTING_GUIDE_ENHANCED.md
├── requirements.txt
├── setup.sh
├── run.sh
├── app/
│   ├── __init__.py
│   ├── main.py              # Flask app & recognition thread
│   ├── config.py            # Configuration
│   ├── database.py          # SQLAlchemy models
│   ├── face_recognition_engine.py  # Face detection/matching
│   └── hardware_controller.py       # GPIO control
├── scripts/
│   ├── capture_images.py    # Image capture utility
│   ├── train_model.py       # Model training
│   └── test_hardware.py     # Hardware testing
├── templates/
│   ├── index.html           # Dashboard
│   ├── users.html           # User management
│   ├── add_user.html        # Add new user
│   └── live_feed.html       # Video stream
├── static/
│   ├── css/style.css        # Styling
│   └── js/main.js           # Frontend scripts
├── dataset/                 # User training images
├── models/                  # Trained models
└── logs/                    # Application logs
```

## Contributing
Improvements and bug reports welcome!

## License
MIT License - See LICENSE file for details

## Support & Documentation

- **Setup Issues**: See `SETUP_COMPLETE.md`
- **Testing Guide**: See `TESTING_GUIDE_ENHANCED.md`
- **Configuration**: Edit `app/config.py`
- **Hardware Issues**: Consult GPIO pinout and wiring diagram above

---

**Last Updated**: 2024  
**Version**: 2.0 (Enhanced)  
**Features**: Auto-Training, Motion-Only Recognition, Differential Alerts, Real-Time Dashboard
