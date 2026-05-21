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
        data=str(DATA_YAML_PATH),   # Gunakan path dinamis ke data.yaml
        epochs=100,         # Tingkatkan ke 100 agar lebih akurat
        imgsz=640,          
        batch=4,            # Tingkatkan batch jika RAM cukup
        name='k3_detection',
        project=str(RUNS_DIR), 
        exist_ok=True,
        patience=20,        # Berhenti jika tidak ada kemajuan dalam 20 epoch
        save=True
    )

if __name__ == "__main__":
    train_model()
