from flask import Flask, render_template, Response
import cv2
import os
import threading
import time
from ultralytics import YOLO
from config import MODEL_PATH

from collections import deque

app = Flask(__name__)

# Global variables for shared camera access
camera = None
output_frame = None
lock = threading.Lock()

# Buffer untuk menstabilkan status (Smoothing)
# Menyimpan hasil deteksi 10 frame terakhir
status_buffer = deque(maxlen=10)
attribute_counts_buffer = deque(maxlen=10)

# Load Model YOLO
model_path = str(MODEL_PATH)

if not os.path.exists(model_path):
    model_path = 'yolo26n.pt'
    print(f"Warning: Model training tidak ditemukan. Menggunakan model dasar: {model_path}")
else:
    print(f"BERHASIL MEMUAT MODEL KUSTOM: {model_path}")

model = YOLO(model_path)

# CETAK DAFTAR LABEL MODEL (Untuk Sinkronisasi)
print("\nDaftar Label yang dikenali model ini:")
for id, name in model.names.items():
    print(f"ID {id}: {name}")
print("--------------------------------------\n")

def process_camera():
    global camera, output_frame, lock
    
    # Inisialisasi Kamera (0 untuk webcam bawaan)
    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        print("Error: Tidak bisa membuka kamera.")
        return

    while True:
        success, frame = camera.read()
        if not success:
            continue
        
        # Lakukan Deteksi YOLO (Tingkatkan conf ke 0.25 untuk akurasi lebih baik)
        results = model(frame, stream=True, conf=0.25)
        
        # Inisialisasi variabel untuk frame ini
        has_helmet = False
        has_vest = False
        has_gloves = False
        has_shoes = False
        has_mask = False
        found_person = False
        
        annotated_frame = frame.copy()
        
        for r in results:
            for box in r.boxes:
                cls = int(box.cls[0])
                label = model.names[cls].lower()
                conf = float(box.conf[0])
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                
                # Logika pengecekan atribut
                if any(x in label for x in ['person', 'manajer', 'subkon', 'super']):
                    found_person = True
                    color_bbox = (255, 0, 0) # Biru
                elif 'helm' in label or 'helmet' in label: 
                    has_helmet = True
                    color_bbox = (0, 255, 255) # Kuning
                elif 'vest' in label or 'baju' in label or 'rompi' in label: 
                    has_vest = True
                    color_bbox = (0, 165, 255) # Oranye
                elif 'glove' in label or 'sarung' in label:
                    has_gloves = True
                    color_bbox = (255, 0, 255) # Pink
                elif 'sepatu' in label or 'shoe' in label:
                    has_shoes = True
                    color_bbox = (0, 255, 0) # Hijau
                elif 'mask' in label or 'masker' in label:
                    has_mask = True
                    color_bbox = (255, 255, 0) # Cyan
                else:
                    color_bbox = (200, 200, 200) # Abu-abu

                # Gambar BBox
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color_bbox, 2)
                cv2.putText(annotated_frame, f"{label} {conf:.2f}", (x1, y1-10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color_bbox, 1)

        # Hitung jumlah atribut di frame ini
        current_attributes = [has_helmet, has_vest, has_gloves, has_shoes, has_mask]
        total_attributes = sum(current_attributes)
        
        # Simpan ke buffer untuk smoothing
        if found_person:
            attribute_counts_buffer.append(total_attributes)
            # Ambil rata-rata jumlah atribut dari 10 frame terakhir
            avg_attributes = sum(attribute_counts_buffer) / len(attribute_counts_buffer)
            
            # Logika status berdasarkan rata-rata (Smoothing)
            if avg_attributes >= 3.5: # Toleransi jika terkadang 1 atribut hilang sekejap
                status = "SANGAT LENGKAP"
                color_status = (0, 255, 0)
            elif (has_helmet or any('helm' in str(status_buffer) for _ in range(1))) and \
                 (has_vest or any('vest' in str(status_buffer) for _ in range(1))):
                status = "CUKUP LENGKAP"
                color_status = (0, 165, 255)
            else:
                status = "TIDAK LENGKAP"
                color_status = (0, 0, 255)
            
            status_buffer.append(status)

            cv2.rectangle(annotated_frame, (0, 0), (480, 60), (0, 0, 0), -1)
            cv2.putText(annotated_frame, f"STATUS: {status}", (10, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color_status, 2)
        else:
            attribute_counts_buffer.clear()
            status_buffer.clear()
            cv2.rectangle(annotated_frame, (0, 0), (280, 60), (0, 0, 0), -1)
            cv2.putText(annotated_frame, "MENCARI PEKERJA...", (10, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Encode frame ke JPEG
        ret, buffer = cv2.imencode('.jpg', annotated_frame)
        if ret:
            with lock:
                output_frame = buffer.tobytes()

def gen_frames():
    global output_frame, lock
    while True:
        with lock:
            if output_frame is None:
                continue
            frame = output_frame
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        
        # Batasi frame rate untuk menghemat bandwidth (opsional)
        time.sleep(0.03) 

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    # Jalankan pemrosesan kamera di background thread
    t = threading.Thread(target=process_camera)
    t.daemon = True
    t.start()

    debug_mode = os.getenv('APP_DEBUG', 'False').lower() == 'true'
    port = int(os.getenv('APP_PORT', 5000))
    
    print("\n" + "="*50)
    print("APLIKASI SIAP DIJALANKAN")
    print(f"Browser: http://localhost:{port}/")
    print(f"VLC Stream: http://localhost:{port}/video_feed")
    print("="*50 + "\n")
    
    app.run(host='0.0.0.0', port=port, debug=debug_mode, threaded=True, use_reloader=False)
