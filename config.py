import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables dari file .env
load_dotenv()

# Root direktori proyek
BASE_DIR = Path(__file__).parent.resolve()

# Konfigurasi Path
MODEL_PATH = BASE_DIR / "runs" / "k3_detection" / "weights" / "best.pt"
DATA_YAML_PATH = BASE_DIR / "data.yaml"
RUNS_DIR = BASE_DIR / "runs"
DATASET_DIR = BASE_DIR / "datasets" / "K3_roboflow"
TEST_IMAGE_DIR = DATASET_DIR / "test" / "images"

# Helper function untuk mendapatkan path absolut sebagai string (jika diperlukan oleh library tertentu)
def get_path(path_obj):
    return str(path_obj.absolute())
