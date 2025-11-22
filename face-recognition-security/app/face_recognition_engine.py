import cv2
import numpy as np
import os
from app.config import Config
from app.database import db, User, AccessLog
from datetime import datetime

class FaceRecognitionEngine:
    def __init__(self):
        self.known_faces = []
        self.known_names = []
        self.load_encodings()
        print(f"[INFO] Loaded {len(self.known_names)} known faces")

    def load_encodings(self):
        if os.path.exists(Config.ENCODINGS_PATH.replace('.pickle', '.npz')):
            print(f"[INFO] Loading encodings from {Config.ENCODINGS_PATH.replace('.pickle', '.npz')}")
            data = np.load(Config.ENCODINGS_PATH.replace('.pickle', '.npz'))
            self.known_faces = data['faces']
            self.known_names = data['names']
        else:
            print("[WARNING] No encodings file found. Train the model first!")

    def reload_encodings(self):
        self.known_faces = []
        self.known_names = []
        self.load_encodings()

    def recognize_faces(self, frame):
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        results = []
        for (x, y, w, h) in faces:
            face_img = cv2.resize(gray[y:y+h, x:x+w], (100, 100))
            name = "Unknown"
            confidence = 0.0
            # Compare with known faces using mean squared error
            if len(self.known_faces) > 0:
                errors = [np.mean((face_img - kf) ** 2) for kf in self.known_faces]
                min_error = min(errors)
                best_match_index = np.argmin(errors)
                # Threshold for recognition (tune as needed)
                if min_error < 2000:
                    name = str(self.known_names[best_match_index])
                    confidence = max(0, 1 - min_error / 2000)
            results.append({
                'name': name,
                'location': (y, x+w, y+h, x),
                'confidence': confidence
            })
        return results

    def draw_results(self, frame, results):
        for result in results:
            name = result['name']
            top, right, bottom, left = result['location']
            confidence = result['confidence']
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            label = f"{name} ({confidence:.2%})" if name != "Unknown" else name
            cv2.putText(frame, label, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
        return frame

    def log_access(self, name, status, confidence=None):
        try:
            log_entry = AccessLog(user_name=name if name != "Unknown" else None, status=status, confidence=confidence)
            db.session.add(log_entry)
            if name != "Unknown":
                user = User.query.filter_by(name=name).first()
                if user:
                    user.last_access = datetime.utcnow()
                    user.access_count += 1
            db.session.commit()
        except Exception as e:
            print(f"[ERROR] Failed to log access: {e}")
            db.session.rollback()

_recognition_engine = None
def get_recognition_engine():
    global _recognition_engine
    if _recognition_engine is None:
        _recognition_engine = FaceRecognitionEngine()
    return _recognition_engine
