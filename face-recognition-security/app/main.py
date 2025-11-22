from flask import Flask, render_template, Response, request, jsonify, redirect, url_for, current_app
import cv2
import os
import shutil
from threading import Thread, Event
import time
from app.config import Config
from app.database import db, init_db, User, AccessLog
from app.face_recognition_engine import get_recognition_engine
from app.hardware_controller import get_hardware_controller
app = Flask(__name__)
app.config.from_object(Config)
init_db(app)
camera = None
recognition_enabled = Event()
recognition_enabled.set()
class VideoCamera:
    def __init__(self):
        # For USB camera, device index is usually 0
        self.video = cv2.VideoCapture(0)
        self.video.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAMERA_WIDTH)
        self.video.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAMERA_HEIGHT)
        self.video.set(cv2.CAP_PROP_FPS, Config.CAMERA_FPS)
        if not self.video.isOpened():
            raise ValueError("Unable to open USB camera")
    def __del__(self):
        if self.video:
            self.video.release()
    def get_frame(self):
        success, frame = self.video.read()
        if not success:
            return None
        return frame
    def get_jpeg_frame(self):
        frame = self.get_frame()
        if frame is None:
            return None
        ret, jpeg = cv2.imencode('.jpg', frame)
        return jpeg.tobytes() if ret else None

def recognition_thread():
    recognition_engine = get_recognition_engine()
    hardware = get_hardware_controller()
    cap = cv2.VideoCapture(0)
    last_recognition_time = 0
    recognition_cooldown = 3
    print("[INFO] Recognition thread started")
    while True:
        if not recognition_enabled.is_set():
            time.sleep(0.1)
            continue
        if hardware.is_person_detected():
            current_time = time.time()
            if current_time - last_recognition_time < recognition_cooldown:
                time.sleep(0.1)
                continue
            ret, frame = cap.read()
            if not ret:
                continue
            print("[INFO] Motion detected, performing face recognition (OpenCV)...")
            results = recognition_engine.recognize_faces(frame)
            if results:
                authorized = False
                for result in results:
                    name = result['name']
                    confidence = result['confidence']
                    if name != "Unknown" and confidence > 0.4:
                        print(f"[SUCCESS] Authorized user: {name} ({confidence:.2%})")
                        hardware.unlock_door()
                        hardware.reset_failed_attempts()
                        with current_app.app_context():
                            recognition_engine.log_access(name, 'granted', confidence)
                        authorized = True
                        break
                if not authorized:
                    print("[DENIED] Unknown person detected")
                    hardware.handle_failed_attempt()
                    with current_app.app_context():
                        recognition_engine.log_access("Unknown", 'denied')
            last_recognition_time = current_time
        time.sleep(0.1)
    cap.release()
@app.route('/')
def index():
    total_users = User.query.count()
    recent_logs = AccessLog.query.order_by(AccessLog.timestamp.desc()).limit(10).all()
    return render_template('index.html', total_users=total_users, recent_logs=recent_logs)
@app.route('/users')
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('users.html', users=all_users)
@app.route('/add_user', methods=['GET', 'POST'])
def add_user():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            return jsonify({'error': 'Name is required'}), 400
        if User.query.filter_by(name=name).first():
            return jsonify({'error': 'User already exists'}), 400
        user_dir = os.path.join(Config.DATASET_PATH, name)
        os.makedirs(user_dir, exist_ok=True)
        new_user = User(name=name)
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'success': True, 'user_id': new_user.id})
    return render_template('add_user.html')
@app.route('/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    user_dir = os.path.join(Config.DATASET_PATH, user.name)
    if os.path.exists(user_dir):
        shutil.rmtree(user_dir)
    db.session.delete(user)
    db.session.commit()
    from scripts.train_model import train_model
    train_model()
    get_recognition_engine().reload_encodings()
    return redirect(url_for('users'))
@app.route('/live_feed')
def live_feed():
    return render_template('live_feed.html')
def generate_frames():
    recognition_engine = get_recognition_engine()
    camera = VideoCamera()
    while True:
        frame = camera.get_frame()
        if frame is None:
            continue
        if recognition_enabled.is_set():
            results = recognition_engine.recognize_faces(frame)
            frame = recognition_engine.draw_results(frame, results)
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
@app.route('/api/logs')
def api_logs():
    logs = AccessLog.query.order_by(AccessLog.timestamp.desc()).limit(50).all()
    return jsonify([log.to_dict() for log in logs])
@app.route('/api/toggle_recognition', methods=['POST'])
def toggle_recognition():
    if recognition_enabled.is_set():
        recognition_enabled.clear()
        return jsonify({'status': 'disabled'})
    else:
        recognition_enabled.set()
        return jsonify({'status': 'enabled'})
if __name__ == '__main__':
    # Start recognition thread within app context
    with app.app_context():
        recognition_thread_obj = Thread(target=recognition_thread, daemon=True)
        recognition_thread_obj.start()
    app.run(host=Config.FLASK_HOST, port=Config.FLASK_PORT, threaded=True)
