# Face Recognition Security System - Enhanced Testing Guide

This guide covers testing your complete face recognition home security system on Raspberry Pi 4 with all enhanced features including auto-training, motion-triggered recognition, and differential buzzer alerts.

## 1. Prerequisites
- Hardware connected (Motion sensor GPIO17, Buzzer GPIO27, Actuator GPIO22, USB camera)
- All Python dependencies installed (see `requirements.txt`)
- Virtual environment activated
- Internet connection for web access
- Raspberry Pi 4 with at least 2GB RAM

## 2. Hardware Test

### Test All Components
```bash
python scripts/test_hardware.py
```
Expected output:
- Motion sensor: Move in front - should detect motion
- Buzzer: Should sound for 2 seconds
- Actuator: Should lock/unlock twice

### Verify GPIO Pins
```bash
# Test motion sensor (GPIO17)
python -c "import RPi.GPIO as GPIO; GPIO.setmode(GPIO.BCM); GPIO.setup(17, GPIO.IN); print('Motion detected' if GPIO.input(17) else 'No motion')"

# Test buzzer output (GPIO27)
python -c "import RPi.GPIO as GPIO; GPIO.setmode(GPIO.BCM); GPIO.setup(27, GPIO.OUT); GPIO.output(27, GPIO.HIGH); print('Buzzer ON'); GPIO.output(27, GPIO.LOW); print('Buzzer OFF')"
```

## 3. Camera Test
Check if USB camera is working:
```bash
python -c "import cv2; cap = cv2.VideoCapture(0); ret, frame = cap.read(); print('✓ Camera working' if ret else '✗ Camera not detected'); cap.release()"
```

## 4. Setup Process - Add Your First User

### Step 1: Start the Web Server
```bash
./run.sh
```
- Application starts on `http://localhost:5000`
- From another device on network: `http://<raspberry-pi-ip>:5000`

### Step 2: Create User via Web Dashboard
- Navigate to **Users** page
- Click **➕ Add User** button
- Enter username and click **Create User**
- User directory is created automatically

### Step 3: Capture Face Images
```bash
python scripts/capture_images.py <username>
```
Interactive mode:
- Position your face in front of camera (30-40 cm away)
- Press **SPACE** to capture (aim for 30+ images from different angles)
- Press **ESC** when finished
- Images saved to `dataset/<username>/`

### Step 4: Model Auto-Training (Automatic)
After capturing images:
- System automatically trains the model in background
- This happens when you create a new user or through the web interface
- Check dashboard for confirmation
- Model saved to `models/encodings.npz`

### Verify User Registration
Navigate to **Dashboard** and check:
- User count increased
- User listed under **Users** page
- Last access shows recent activity

## 5. Face Recognition Engine Test

### Check Loaded Users
```bash
python -c "from app.face_recognition_engine import get_recognition_engine; engine = get_recognition_engine(); print(f'Loaded users: {set(engine.known_names)}')"
```

### Test Recognition with Sample Image
```bash
python -c "
import cv2
from app.face_recognition_engine import get_recognition_engine

engine = get_recognition_engine()
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
if ret:
    results = engine.recognize_faces(frame)
    for r in results:
        print(f\"Face detected: {r['name']} (confidence: {r['confidence']:.2%})\")
cap.release()
"
```

## 6. Run the Full Application

### Start Application
```bash
./run.sh
```
Features:
- Flask server runs on port 5000
- Recognition thread starts automatically
- Hardware monitoring is active
- Real-time logging enabled

### Access Web Dashboard
Open browser and navigate to:
- Local network: `http://<raspberry-pi-ip>:5000`
- Local machine: `http://localhost:5000`

## 7. Web Interface Testing

### Dashboard Page Features
- ✓ **Live System Status**: Shows active/paused state with pulsing indicator
- ✓ **Toggle Recognition**: Enable/disable face recognition instantly
- ✓ **Statistics Panel**: Total users, recent attempts, granted access count
- ✓ **Real-Time Logs**: Auto-refreshes every 3 seconds (toggle available)
- ✓ **Status Badges**: 
  - 🟢 GRANTED (known user detected)
  - 🔴 DENIED (unknown user detected)
- ✓ **Toast Notifications**: Appear for each detection event
- ✓ **Timestamp Tracking**: All events logged with precise timestamps

### Users Page (Dual View)
- ✓ **Card View**: Visual user cards with registration date, last access, access count
- ✓ **Table View**: Traditional table layout (toggle between views)
- ✓ **User Statistics**: Quick access badge showing access count
- ✓ **User Management**: Add/delete users with confirmation dialogs
- ✓ **View Preference**: Saves your view preference (card/table)

### Add User Page (Enhanced)
- ✓ **Input Validation**: Username uniqueness and required field checks
- ✓ **Progress Indicator**: Visual feedback during user creation
- ✓ **Status Messages**: Clear success/error indicators
- ✓ **Auto-Capture Instructions**: Displays exact command to run
- ✓ **Auto-Training Info**: Explains automatic model training process
- ✓ **Enter Key Support**: Create user by pressing Enter

### Live Feed Page
- ✓ **Real-Time Video Stream**: 30 FPS camera stream
- ✓ **Face Detection**: Live detection with green/red bounding boxes
- ✓ **Confidence Display**: Shows match confidence for recognized faces
- ✓ **Status Overlay**: Current detection status on video

## 8. Feature Testing - Enhanced Alerts & Motion Detection

### Test Motion-Only Recognition
1. Verify motion sensor is properly connected to GPIO17
2. Movement in front of sensor should trigger recognition
3. No motion = no face recognition (energy efficient)
4. Check terminal for "[INFO] Motion detected" messages

### Test Authorized User Alert (Known User)
1. Approach motion sensor to trigger detection
2. Show your face to camera (look towards camera)
3. Expected behavior:
   - ✓ System recognizes you by name
   - ✓ **Buzzer sounds ONCE** (0.5 second beep - different from unauthorized!)
   - ✓ Door unlocks (GPIO22 HIGH for 5 seconds)
   - ✓ Dashboard shows **"GRANTED"** status with confidence percentage
   - ✓ Green notification toast appears
   - ✓ Access log updated with timestamp and confidence
   - ✓ User's "last access" time updated

### Test Unauthorized User Alert (Unknown Face)
1. Have different person approach motion sensor
2. Unknown face shown to camera
3. Expected behavior:
   - ✓ System detects face but finds no match
   - ✓ **Buzzer sounds continuously for 10 seconds** (distinct from authorized!)
   - ✓ Door stays locked
   - ✓ Dashboard shows **"DENIED"** status
   - ✓ Red notification toast appears
   - ✓ Access log records as "Unknown" user
   - ✓ After 10 seconds, buzzer stops

### Test Recognition Cooldown
1. Stand in front of camera continuously
2. Face recognition only executes every 3 seconds (configurable)
3. Prevents duplicate rapid alerts and excessive processing

## 9. Logging and Audit Trail

### Real-Time Dashboard Logging
- Auto-refresh every 3 seconds (can be toggled)
- Shows up to 50 most recent access logs
- Each log displays: timestamp, user/status, access decision, confidence level
- Sort by newest first (most recent at top)

### Access Log Database Inspection
```bash
python -c "
from app.database import AccessLog, db
from app import app

with app.app_context():
    logs = AccessLog.query.order_by(AccessLog.timestamp.desc()).limit(10).all()
    for log in logs:
        status = '✓ GRANTED' if log.status == 'granted' else '✗ DENIED'
        print(f\"{log.timestamp} - {log.user_name or 'Unknown'}: {status} ({log.confidence:.2%})\")
"
```

### Export Audit Logs
```bash
python -c "
import json
from app.database import AccessLog
from app import app

with app.app_context():
    logs = AccessLog.query.order_by(AccessLog.timestamp.desc()).all()
    log_data = [log.to_dict() for log in logs]
    with open('access_logs.json', 'w') as f:
        json.dump(log_data, f, indent=2, default=str)
    print(f'✓ Exported {len(log_data)} logs to access_logs.json')
"
```

### User Statistics
```bash
python -c "
from app.database import User, AccessLog
from app import app

with app.app_context():
    users = User.query.all()
    for user in users:
        print(f\"{user.name}: {user.access_count} accesses (Last: {user.last_access})\")
"
```

## 10. Performance Monitoring

### Check Recognition Performance
- Monitor terminal for timing information
- Look for "[INFO] Motion detected" and "[SUCCESS]" messages
- Verify 3-second cooldown between recognitions
- Check confidence scores are between 0-100%

### System Resource Usage
```bash
# Monitor Raspberry Pi CPU/Memory while running
top -b -n 1 | head -15

# Check Python process memory
ps aux | grep "python.*main.py"
```

### Database Statistics
```bash
python -c "
from app.database import User, AccessLog
from app import app

with app.app_context():
    users = User.query.all()
    total_logs = AccessLog.query.count()
    granted = AccessLog.query.filter_by(status='granted').count()
    denied = AccessLog.query.filter_by(status='denied').count()
    
    print(f'📊 System Statistics')
    print(f'─────────────────────')
    print(f'Total Users: {len(users)}')
    print(f'Total Access Attempts: {total_logs}')
    print(f'✓ Granted: {granted} ({granted/max(total_logs,1)*100:.1f}%)')
    print(f'✗ Denied: {denied} ({denied/max(total_logs,1)*100:.1f}%)')
"
```

## 11. Full System Integration Test

### Step-by-Step End-to-End Test
1. **Hardware Verification**: Run `python scripts/test_hardware.py`
   - Confirm motion sensor, buzzer, and actuator working

2. **Application Start**: Run `./run.sh`
   - Check no errors in terminal output
   - Should see "[INFO] Recognition thread started"

3. **Web Access**: Open browser to http://localhost:5000
   - Dashboard loads successfully
   - No 404 or template errors

4. **Add Multiple Users**: Create 2-3 test users
   - Create User 1, capture 30+ images
   - Create User 2, capture 30+ images
   - Watch auto-training in background

5. **Test Recognition**:
   - User 1 approaches → Single beep, door unlocks, GRANTED logged
   - User 2 approaches → Single beep, door unlocks, GRANTED logged
   - Unknown person → Continuous 10-second buzzer, DENIED logged

6. **Verify Logging**:
   - Dashboard auto-updates with each detection
   - All detections recorded with timestamps
   - Confidence percentages displayed
   - User access counts increase

7. **Test Controls**:
   - Disable recognition → system pauses
   - Motion no longer triggers recognition
   - Enable recognition → system resumes
   - Recognition works again

## 12. Advanced Testing

### Testing with Different Lighting
- Test with bright light
- Test with low light (near-infrared might affect camera)
- Test with shadows
- Verify confidence scores vary but still work

### Testing Recognition Distance
- Test face at 20cm (very close)
- Test face at 50cm (normal distance)
- Test face at 100cm (far)
- Note: Optimal distance typically 30-60cm

### Testing Multiple Faces
- Have 2 people approach simultaneously
- Verify both detected and logged
- Check confidence for each person

### Stress Testing
- Capture 100+ images per user
- Add 10+ users to system
- Monitor performance and response times
- Check for memory leaks

## 13. Troubleshooting

### Recognition Not Triggering
**Problem**: Face recognition thread running but no detections
**Solutions**:
- Check motion sensor: `python -c "import RPi.GPIO as GPIO; GPIO.setmode(GPIO.BCM); GPIO.setup(17, GPIO.IN); print('Motion detected' if GPIO.input(17) else 'No motion')"` 
- Verify camera: `python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"`
- Check terminal for "[INFO] Motion detected" messages
- Check GPIO17 physical connection

### Buzzer Not Sounding for Authorized Users
**Problem**: Known user detected but buzzer doesn't beep
**Solutions**:
- Test buzzer directly: `python -c "import RPi.GPIO as GPIO, time; GPIO.setmode(GPIO.BCM); GPIO.setup(27, GPIO.OUT); GPIO.output(27, GPIO.HIGH); time.sleep(0.5); GPIO.output(27, GPIO.LOW)"`
- Check GPIO27 physical connections
- Verify buzzer polarity (red = positive)
- Test with longer duration: `time.sleep(1)`

### Buzzer Not Continuous for Unknown Users
**Problem**: Continuous alarm not working for unknown people
**Solutions**:
- Check that unknown person's confidence < 0.4 threshold
- Verify buzzer hardware works (test above)
- Check threading module imported in hardware_controller.py
- Ensure GPIO27 not in use by another process

### Camera Lag or Freezing
**Problem**: Video feed slow or frame drops
**Solutions**:
- Reduce frame rate in config.py: `CAMERA_FPS = 15`
- Reduce resolution: `CAMERA_WIDTH = 320, CAMERA_HEIGHT = 240`
- Use cheaper USB hub (more power)
- Monitor CPU: `top` command

### Users Not Appearing in Recognition
**Problem**: Captured user images but recognition not working
**Solutions**:
- Verify `models/encodings.npz` exists: `ls -l models/encodings.npz`
- Check model contains users: `python -c "import numpy as np; data = np.load('models/encodings.npz'); print(list(data['names']))"`
- Re-run training: `python scripts/train_model.py`
- Reload engine: Restart `./run.sh`
- Verify images exist: `ls dataset/<username>/`

### Dashboard Logs Not Updating
**Problem**: Real-time logs not refreshing
**Solutions**:
- Check auto-refresh is enabled (green toggle on dashboard)
- Verify motion detection is working (should see updates)
- Open browser console (F12) for fetch errors
- Ensure Flask app is running (check terminal output)
- Reload page (Ctrl+R or Cmd+R)

### "No module named 'app'" Error
**Problem**: Application won't start with import error
**Solutions**:
- Ensure run.sh uses `python3 -m app.main` not `python3 app/main.py`
- Check you're in project root directory
- Verify virtual environment activated: `source myenv/bin/activate`
- Check Python path: `echo $PYTHONPATH`

### GPIO Already in Use Error
**Problem**: GPIO pins show "already in use"
**Solutions**:
- Kill any other Python processes: `pkill -f python`
- Check no other face recognition instances running: `ps aux | grep app.main`
- Reboot Raspberry Pi: `sudo reboot`
- Clean GPIO state: `python -c "import RPi.GPIO; RPi.GPIO.cleanup()"`

---

**For additional help, check the README.md or contact your system administrator.**

Last Updated: 2024
Enhanced Features: Auto-Training, Motion-Only Recognition, Differential Buzzer Alerts, Real-Time Logging
