import cv2
from ultralytics import YOLO

def main():
    # 1. Load Model YOLO26 (Versi Terbaru 2026)
    # GANTI 'yolo26n.pt' dengan path ke model hasil training Anda, misalnya:
    # model = YOLO('runs/detect/k3_detection/weights/best.pt')
    model_path = 'yolo26n.pt' # Default menggunakan model umum
    
    try:
        model = YOLO(model_path)
        print(f"Berhasil memuat model: {model_path}")
    except Exception as e:
        print(f"Gagal memuat model: {e}")
        return

    # 2. Inisialisasi Kamera atau Video
    # Gunakan 0 untuk webcam default
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Tidak dapat membuka kamera.")
        return

    print("Tekan 'q' untuk keluar.")

    while True:
        # Baca frame dari kamera
        ret, frame = cap.read()
        if not ret:
            break

        # 3. Lakukan Deteksi (Filter: Manusia + Atribut K3)
        # 0-9 adalah indeks kelas dari dataset Roboflow Anda
        results = model(frame, stream=True, classes=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9])

        # 4. Visualisasi & Logika Kelengkapan
        for r in results:
            annotated_frame = r.plot()
            
            # Inisialisasi status
            has_helmet = False
            has_vest = False

            # Iterasi setiap objek yang terdeteksi
            for box in r.boxes:
                cls = int(box.cls[0])
                label = model.names[cls].lower()
                
                if 'helmet' in label or 'helm' in label:
                    has_helmet = True
                if 'vest' in label or 'rompi' in label:
                    has_vest = True

            # --- TAMBAHKAN LOGIKA ANDA DI SINI ---
            # Contoh: Menampilkan status kelengkapan di layar
            status_text = "STATUS: "
            if has_helmet and has_vest:
                status_text += "LENGKAP"
                color = (0, 255, 0) # Hijau
            else:
                missing = []
                if not has_helmet: missing.append("Helm")
                if not has_vest: missing.append("Rompi")
                status_text += f"TIDAK LENGKAP (Kurang: {', '.join(missing)})"
                color = (0, 0, 255) # Merah

            cv2.putText(annotated_frame, status_text, (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        # Tampilkan frame yang sudah dianotasi
        cv2.imshow("Deteksi Atribut K3 - YOLO v11", annotated_frame)

        # Keluar jika tombol 'q' ditekan
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Bersihkan resource
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
