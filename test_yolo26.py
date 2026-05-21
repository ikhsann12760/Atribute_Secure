from ultralytics import YOLO
import cv2
import os
from config import MODEL_PATH

def test_latest_yolo26():
    # Menggunakan model kustom jika tersedia, jika tidak gunakan model dasar
    model_path = str(MODEL_PATH)
    if os.path.exists(model_path):
        print(f"Memuat Model Kustom: {model_path}")
        model = YOLO(model_path)
    else:
        print("Model kustom tidak ditemukan. Memuat YOLO26s (Base Model)...")
        model = YOLO('yolo26s.pt') 

    print("Memulai deteksi... Tekan 'q' pada jendela gambar untuk berhenti.")
    
    # YOLO26 mendukung inferensi end-to-end yang sangat cepat
    results = model.predict(
        source='0',     
        show=True,      
        conf=0.25, # Turunkan conf agar lebih sensitif
        stream=True     
    )

    for r in results:
        pass

if __name__ == "__main__":
    test_latest_yolo26()
