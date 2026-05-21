import cv2
import os
from ultralytics import YOLO
from config import MODEL_PATH, TEST_IMAGE_DIR

# Path Model
model_path = str(MODEL_PATH)

if not os.path.exists(model_path):
    print(f"Error: Model {model_path} tidak ditemukan!")
    exit()

model = YOLO(model_path)

# Ambil satu gambar dari dataset untuk pengujian
test_image_dir = str(TEST_IMAGE_DIR)
if os.path.exists(test_image_dir):
    images = [f for f in os.listdir(test_image_dir) if f.endswith(('.jpg', '.png', '.jpeg'))]
    if images:
        test_image_path = os.path.join(test_image_dir, images[0])
        print(f"Menguji model pada gambar: {test_image_path}")
        
        results = model(test_image_path, conf=0.1)
        
        print("\n--- HASIL DETEKSI ---")
        for r in results:
            for box in r.boxes:
                cls = int(box.cls[0])
                label = model.names[cls]
                conf = float(box.conf[0])
                print(f"Label: {label}, Confidence: {conf:.2f}")
        print("----------------------\n")
        
        if not results[0].boxes:
            print("Peringatan: Tidak ada objek yang terdeteksi. Mungkin model butuh lebih banyak epoch training.")
    else:
        print("Tidak ada gambar di folder test untuk diuji.")
else:
    print(f"Folder test {test_image_dir} tidak ditemukan.")
