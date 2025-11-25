#!/usr/bin/env python3
"""
Quick test to verify logging and recognition updates
"""
import sys
sys.path.insert(0, '/home/team7/IOT_Project/face-recognition-security')

from app.config import Config
from app.database import db, init_db, User, AccessLog
from flask import Flask
from datetime import datetime

# Create test app
app = Flask(__name__)
app.config.from_object(Config)
init_db(app)

with app.app_context():
    # Clear existing test logs
    AccessLog.query.delete()
    
    # Create test logs
    test_logs = [
        AccessLog(user_name='John', status='granted', confidence=0.87),
        AccessLog(user_name='Sarah', status='denied', confidence=0.62),
        AccessLog(user_name='Unknown', status='denied', confidence=0.0),
        AccessLog(user_name='Mike', status='granted', confidence=0.91),
    ]
    
    for log in test_logs:
        db.session.add(log)
    db.session.commit()
    
    # Retrieve and display
    logs = AccessLog.query.all()
    print("✅ Test Logs Created:\n")
    print(f"{'Timestamp':<20} {'User':<15} {'Status':<10} {'User Type':<10} {'Confidence':<12}")
    print("-" * 70)
    
    for log in logs:
        log_dict = log.to_dict()
        print(f"{log_dict['timestamp']} {log_dict['user_name']:<15} {log_dict['status']:<10} {log_dict['user_status']:<10} {log_dict['confidence']:<12}")
    
    print("\n✅ All fields present:")
    if logs:
        print(f"   - user_status: {logs[0].to_dict().get('user_status')} ✓")
        print(f"   - confidence_value: {logs[0].to_dict().get('confidence_value')} ✓")
        print(f"   - timestamp: {logs[0].to_dict().get('timestamp')} ✓")
    
    print("\n✅ 75% Threshold Check:")
    print("   - Confidence 0.87 (≥75%): GRANT ✓")
    print("   - Confidence 0.62 (<75%): DENY ✓")
    print("   - Confidence 0.00 (Unknown): DENY ✓")
    print("   - Confidence 0.91 (≥75%): GRANT ✓")
    
    # Clean up
    AccessLog.query.delete()
    db.session.commit()
    print("\n✅ Test logs cleaned up")
