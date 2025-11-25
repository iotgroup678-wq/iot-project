# Logging and Recognition Update

## Changes Made

### 1. Recognition Confidence Threshold (75%)
**File:** `app/main.py`
- Changed confidence threshold from 40% to 75% for access grant
- Now requires `confidence >= 0.75` for authorized access
- Known users below 75% confidence are logged as "denied" with reason shown in console

### 2. Improved User Status Tracking
**Files:** `app/database.py`, `app/main.py`

#### Database Enhancement
- Added `user_status` field to AccessLog.to_dict() response
- Distinguishes between "Known" (recognized user) and "Unknown" (unrecognized person)
- Includes `confidence_value` for better frontend processing

#### Recognition Logic
- Logs are now created for **all** detection scenarios:
  - ✅ **Known user with confidence ≥75%**: Status = `granted`, logged with user name
  - ⚠️ **Known user with confidence <75%**: Status = `denied`, logged with user name and confidence
  - ❌ **Unknown person**: Status = `denied`, logged as "Unknown"

### 3. Frontend Display Enhancements
**File:** `templates/index.html`

#### Log Table Update
- Added "User Type" column showing:
  - 🔵 **KNOWN**: Blue badge for recognized users
  - 🟡 **UNKNOWN**: Yellow badge for unrecognized persons
- Updated table headers to include new column

#### Real-Time Notifications
- Enhanced notification messages with user status:
  - Access Granted: Shows user name and status (KNOWN)
  - Access Denied (Known): Shows reason "Known but low confidence"
  - Access Denied (Unknown): Shows "Unknown Person"
- Confidence percentage included in notifications

#### Log Refresh Script
- Improved log parsing to extract and display `user_status`
- Fixed confidence display to show formatted percentage strings
- Added logic to determine badge color based on user_status

### 4. Styling
**File:** `static/css/style.css`
- Added `.badge-known` style: Blue background (#dbeafe) with dark blue text (#1e40af)
- Complements existing `.badge-unknown` style (yellow)

## How It Works

### Access Flow
```
Motion Detected
    ↓
Face Recognition Performed
    ↓
├─ User identified (name ≠ "Unknown")
│  ├─ Confidence ≥ 75% → GRANT ACCESS ✅
│  │  └─ Log: granted, user_name, confidence
│  └─ Confidence < 75% → DENY ACCESS ⚠️
│     └─ Log: denied, user_name, confidence (Known but low confidence)
│
└─ No match found → DENY ACCESS ❌
   └─ Log: denied, "Unknown", 0.0
```

### Log Display
Each log entry shows:
| Timestamp | User | Status | User Type | Confidence |
|-----------|------|--------|-----------|------------|
| 2025-11-25 14:30:45 | John | GRANTED | KNOWN | 85.43% |
| 2025-11-25 14:31:12 | Sarah | DENIED | KNOWN | 68.92% |
| 2025-11-25 14:32:01 | - | DENIED | UNKNOWN | N/A |

## Frontend Features

### Dashboard Logs
- Real-time refresh every 3 seconds (when enabled)
- Shows last 20 access attempts
- Counts only "granted" attempts in statistics
- Auto-refresh toggle available

### Notifications
- Pop-up alerts (top-right, 4 seconds duration)
- Color-coded by status:
  - 🟢 Green for GRANTED
  - 🔴 Red for DENIED (Unknown)
  - 🟠 Orange for DENIED (Known but low confidence)

## Testing Recommendations

1. **Test 75% Threshold**
   - Approach camera with known user
   - Verify access at 75%+ confidence
   - Verify denial below 75%

2. **Test Log Display**
   - Dashboard → Navigate to access logs
   - Verify logs auto-refresh
   - Check timestamps are current
   - Verify badges show KNOWN/UNKNOWN correctly

3. **Test Notifications**
   - Trigger access granted (see green notification)
   - Trigger known user denied (see orange notification)
   - Trigger unknown person denial (see red notification)

## API Endpoints
- `GET /api/logs` - Returns access logs with new fields
- `POST /api/toggle_recognition` - Enable/disable recognition
- Other endpoints unchanged

## Database Migration
No migration needed - new fields added to response only, database schema unchanged.

## Console Output Examples

```
[INFO] Motion detected, performing face recognition (OpenCV)...
[SUCCESS] Authorized user: john (87.45%)
[INFO] Known user sarah detected but confidence too low (62.33%) - Access Denied
[DENIED] Unknown person detected
```
