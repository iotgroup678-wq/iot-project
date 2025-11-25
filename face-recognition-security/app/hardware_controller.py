import RPi.GPIO as GPIO
import time
from threading import Thread
from app.config import Config
class HardwareController:
    def __init__(self):
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        self.motion_sensor_pin = Config.MOTION_SENSOR_PIN  # Use motion sensor pin from config
        self.buzzer_pin = Config.BUZZER_PIN
        self.actuator_pin = Config.ACTUATOR_PIN
        GPIO.setup(self.motion_sensor_pin, GPIO.IN)
        GPIO.setup(self.buzzer_pin, GPIO.OUT)
        GPIO.setup(self.actuator_pin, GPIO.OUT)
        GPIO.output(self.buzzer_pin, GPIO.LOW)
        GPIO.output(self.actuator_pin, GPIO.LOW)
        self.failed_attempts = 0
        print("[INFO] Hardware controller initialized (Motion sensor mode)")
    def is_person_detected(self):
        return GPIO.input(self.motion_sensor_pin) == GPIO.HIGH
    def unlock_door(self):
        print("[HARDWARE] Unlocking door...")
        GPIO.output(self.actuator_pin, GPIO.HIGH)
        time.sleep(Config.LOCK_DURATION)
        self.lock_door()
    def lock_door(self):
        print("[HARDWARE] Locking door...")
        GPIO.output(self.actuator_pin, GPIO.LOW)
    def sound_buzzer(self, duration=None):
        duration = duration or Config.BUZZER_DURATION
        print(f"[HARDWARE] Sounding buzzer for {duration}s")
        GPIO.output(self.buzzer_pin, GPIO.HIGH)
        time.sleep(duration)
        GPIO.output(self.buzzer_pin, GPIO.LOW)
    
    def sound_buzzer_known(self):
        """Single beep for known user"""
        print("[HARDWARE] Beep for known user")
        GPIO.output(self.buzzer_pin, GPIO.HIGH)
        time.sleep(0.5)
        GPIO.output(self.buzzer_pin, GPIO.LOW)
    
    def sound_buzzer_unknown(self):
        """Continuous buzzer for unknown user (10 seconds)"""
        print("[HARDWARE] Continuous buzzer for unknown user (10s)")
        Thread(target=self.sound_buzzer, args=(Config.BUZZER_UNKNOWN_DURATION,)).start()
    def handle_failed_attempt(self):
        self.failed_attempts += 1
        print(f"[SECURITY] Failed attempt {self.failed_attempts}/{Config.MAX_FAILED_ATTEMPTS}")
        if self.failed_attempts >= Config.MAX_FAILED_ATTEMPTS:
            print("[SECURITY] Maximum attempts reached! Sounding alarm...")
            Thread(target=self.sound_buzzer, args=(5,)).start()
            self.failed_attempts = 0
    def reset_failed_attempts(self):
        self.failed_attempts = 0
    def cleanup(self):
        GPIO.cleanup()
        print("[INFO] GPIO cleanup complete")
_hardware_instance = None
def get_hardware_controller():
    global _hardware_instance
    if _hardware_instance is None:
        _hardware_instance = HardwareController()
    return _hardware_instance
