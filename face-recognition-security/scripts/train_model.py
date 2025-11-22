import cv2
import os
from pathlib import Path
import numpy as np

def train_model():
    project_dir = Path(__file__).parent.parent
    dataset_dir = project_dir / 'dataset'
    encodings_path = project_dir / 'models' / 'encodings.npz'
    encodings_path.parent.mkdir(exist_ok=True)
    print("[INFO] Processing faces...")
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    known_faces = []
    known_names = []
    for user_dir in dataset_dir.iterdir():
        if not user_dir.is_dir():
            continue
        user_name = user_dir.name
        print(f"[INFO] Processing images for {user_name}")
        image_count = 0
        for image_path in user_dir.glob('*.jpg'):
            image = cv2.imread(str(image_path))
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
            for (x, y, w, h) in faces:
                face_img = gray[y:y+h, x:x+w]
                face_img = cv2.resize(face_img, (100, 100))
                known_faces.append(face_img)
                known_names.append(user_name)
            image_count += 1
        print(f"[INFO] Processed {image_count} images for {user_name}")
    # Save faces and names as numpy arrays
    np.savez(str(encodings_path), faces=np.array(known_faces), names=np.array(known_names))
    print(f"[SUCCESS] Model trained with {len(known_faces)} face images")
    print(f"[INFO] Unique users: {len(set(known_names))}")

if __name__ == "__main__":
    train_model()
