import RPi.GPIO as GPIO
import time
MOTION_SENSOR_PIN = 17
BUZZER_PIN = 27
ACTUATOR_PIN = 22
def test_hardware():
    print("[INFO] Setting up GPIO...")
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    GPIO.setup(MOTION_SENSOR_PIN, GPIO.IN)
    GPIO.setup(BUZZER_PIN, GPIO.OUT)
    GPIO.setup(ACTUATOR_PIN, GPIO.OUT)
    try:
        print("\n[TEST] Motion Sensor")
        print("Move in front of the sensor...")
        for i in range(10):
            if GPIO.input(MOTION_SENSOR_PIN):
                print("✓ Motion Sensor: DETECTED")
            else:
                print("✗ Motion Sensor: No detection")
            time.sleep(0.5)
        print("\n[TEST] Buzzer")
        print("Buzzer should sound for 2 seconds...")
        GPIO.output(BUZZER_PIN, GPIO.HIGH)
        time.sleep(2)
        GPIO.output(BUZZER_PIN, GPIO.LOW)
        print("✓ Buzzer test complete")
        print("\n[TEST] Actuator (Lock)")
        print("Unlocking...")
        GPIO.output(ACTUATOR_PIN, GPIO.HIGH)
        time.sleep(2)
        print("Locking...")
        GPIO.output(ACTUATOR_PIN, GPIO.LOW)
        time.sleep(1)
        print("✓ Actuator test complete")
        print("\n[SUCCESS] All hardware tests completed!")
    except KeyboardInterrupt:
        print("\n[INFO] Test interrupted")
    finally:
        GPIO.cleanup()
        print("[INFO] GPIO cleanup complete")
if __name__ == "__main__":
    test_hardware()
