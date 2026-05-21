import os
from ultralytics import YOLO
from config import DATASET_DIR, DATA_YAML_PATH, RUNS_DIR

def train_model():
    # 1. Bersihkan cache secara paksa lewat Python
    dataset_path = str(DATASET_DIR)
    for root, dirs, files in os.walk(dataset_path):
        for file in files:
            if file.endswith('.cache'):
                os.remove(os.path.join(root, file))
                print(f"Menghapus cache: {file}")

    # 2. Load Model YOLO26
    model = YOLO('yolo26n.pt') 

    # 3. Mulai Pelatihan
    model.train(
        data=str(DATA_YAML_PATH),   
        epochs=100,         # DISARANKAN: Tingkatkan ke 200-300 jika akurasi masih rendah
        imgsz=640,          # DISARANKAN: Gunakan 800 jika objek kecil (seperti masker/sarung tangan) sulit terdeteksi
        batch=4,            
        name='k3_detection',
        project=str(RUNS_DIR), 
        exist_ok=True,
        patience=20,        
        save=True,
        lr0=0.01,           # Learning rate awal
        optimizer='auto',   # Biarkan YOLO memilih optimizer terbaik (AdamW/SGD)
        augment=True        # Pastikan augmentasi data aktif
    )

if __name__ == "__main__":
    train_model()
