import os
class Config:
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    PROJECT_DIR = os.path.dirname(BASE_DIR)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-change-this'
    FLASK_HOST = '0.0.0.0'
    FLASK_PORT = 5000
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(PROJECT_DIR, "logs", "access_log.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ENCODINGS_PATH = os.path.join(PROJECT_DIR, 'models', 'encodings.npz')
    DATASET_PATH = os.path.join(PROJECT_DIR, 'dataset')
    DETECTION_METHOD = 'hog'
    RECOGNITION_TOLERANCE = 0.6
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    CAMERA_FPS = 30
    MOTION_SENSOR_PIN = 17  # GPIO17 for motion sensor
    BUZZER_PIN = 27
    ACTUATOR_PIN = 22
    MAX_FAILED_ATTEMPTS = 3
    LOCK_DURATION = 5
    BUZZER_DURATION = 2
    BUZZER_UNKNOWN_DURATION = 10  # Continuous buzzer for unknown users
    IMAGES_PER_USER = 30
