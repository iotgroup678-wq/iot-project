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

# Setup Flask app with explicit template and static folders
template_dir = os.path.join(Config.PROJECT_DIR, 'templates')
static_dir = os.path.join(Config.PROJECT_DIR, 'static')
app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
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
        # Only perform recognition when motion is detected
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
                    # Require 75% confidence for access
                    if name != "Unknown" and confidence >= 0.75:
                        print(f"[SUCCESS] Authorized user: {name} ({confidence:.2%})")
                        hardware.unlock_door()
                        hardware.sound_buzzer_known()  # Single beep for known user
                        hardware.reset_failed_attempts()
                        with current_app.app_context():
                            recognition_engine.log_access(name, 'granted', confidence)
                        authorized = True
                        break
                    elif name != "Unknown" and confidence < 0.75:
                        # Known user but below threshold
                        print(f"[INFO] Known user {name} detected but confidence too low ({confidence:.2%}) - Access Denied")
                        with current_app.app_context():
                            recognition_engine.log_access(name, 'denied', confidence)
                if not authorized:
                    print("[DENIED] Unknown person detected")
                    hardware.sound_buzzer_unknown()  # Continuous buzzer for unknown user
                    hardware.handle_failed_attempt()
                    with current_app.app_context():
                        recognition_engine.log_access("Unknown", 'denied', 0.0)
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
        # Auto-train model asynchronously after user creation
        def train_async():
            time.sleep(1)  # Brief delay to ensure images are captured
            try:
                from scripts.train_model import train_model
                print(f"[INFO] Auto-training model for new user: {name}")
                train_model()
                get_recognition_engine().reload_encodings()
                print(f"[SUCCESS] Model auto-trained and reloaded")
            except Exception as e:
                print(f"[ERROR] Auto-training failed: {e}")
        training_thread = Thread(target=train_async, daemon=True)
        training_thread.start()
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
@app.route('/api/capture_image', methods=['POST'])
def capture_image():
    try:
        username = request.form.get('username', '').strip()
        if not username:
            return jsonify({'error': 'Username required'}), 400
        user = User.query.filter_by(name=username).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        # Get image data from frontend
        file = request.files.get('image')
        if not file:
            return jsonify({'error': 'No image provided'}), 400
        # Save image to dataset directory
        import uuid
        user_dir = os.path.join(Config.DATASET_PATH, username)
        os.makedirs(user_dir, exist_ok=True)
        filename = f"{uuid.uuid4().hex}.jpg"
        filepath = os.path.join(user_dir, filename)
        file.save(filepath)
        # Count images for this user
        image_count = len([f for f in os.listdir(user_dir) if f.endswith(('.jpg', '.png'))])
        return jsonify({
            'success': True,
            'message': f'Image {image_count} captured',
            'image_count': image_count,
            'filename': filename
        })
    except Exception as e:
        print(f"[ERROR] Image capture failed: {e}")
        return jsonify({'error': str(e)}), 500
@app.route('/api/train_model', methods=['POST'])
def train_model_api():
    try:
        from scripts.train_model import train_model
        print("[INFO] Manual model training requested")
        train_model()
        get_recognition_engine().reload_encodings()
        return jsonify({
            'success': True,
            'message': 'Model trained successfully'
        })
    except Exception as e:
        print(f"[ERROR] Model training failed: {e}")
        return jsonify({'error': str(e)}), 500
@app.route('/capture')
def capture_page():
    users = User.query.all()
    return render_template('capture.html', users=users)
@app.route('/api/user_images/<username>')
def get_user_images(username):
    try:
        user = User.query.filter_by(name=username).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        user_dir = os.path.join(Config.DATASET_PATH, username)
        if not os.path.exists(user_dir):
            return jsonify({'image_count': 0})
        image_count = len([f for f in os.listdir(user_dir) if f.endswith(('.jpg', '.png'))])
        return jsonify({'image_count': image_count})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
if __name__ == '__main__':
    # Start recognition thread within app context
    with app.app_context():
        recognition_thread_obj = Thread(target=recognition_thread, daemon=True)
        recognition_thread_obj.start()
    app.run(host=Config.FLASK_HOST, port=Config.FLASK_PORT, threaded=True)
