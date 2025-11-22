import cv2
import os
import sys
def capture_images(user_name, num_images=30):
    dataset_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'dataset')
    user_dir = os.path.join(dataset_dir, user_name)
    os.makedirs(user_dir, exist_ok=True)
    print(f"[INFO] Capturing {num_images} images for {user_name}")
    print("[INFO] Press SPACE to capture image, ESC to cancel")
    # For USB camera, device index is usually 0
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    count = 0
    while count < num_images:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to capture frame")
            break
        cv2.putText(frame, f"Images: {count}/{num_images}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Press SPACE to capture", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.imshow('Capture Images', frame)
        key = cv2.waitKey(1) & 0xFF
        if key == 32:
            img_path = os.path.join(user_dir, f"{user_name}_{count:03d}.jpg")
            cv2.imwrite(img_path, frame)
            print(f"[INFO] Captured image {count + 1}/{num_images}")
            count += 1
        elif key == 27:
            print("[INFO] Capture cancelled")
            break
    cap.release()
    cv2.destroyAllWindows()
    print(f"[SUCCESS] Captured {count} images for {user_name}")
    print(f"[INFO] Images saved to: {user_dir}")
    print("[INFO] Run train_model.py to update the recognition model")
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python capture_images.py <user_name> [num_images]")
        sys.exit(1)
    user_name = sys.argv[1]
    num_images = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    capture_images(user_name, num_images)
