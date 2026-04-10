from fastapi import FastAPI, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import shutil
import os

# --- IMPORT BARU UNTUK VIDEO ---
import cv2
import numpy as np

from PIL import Image
from transformers import pipeline

from database import engine, get_db
import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("temp_uploads", exist_ok=True)

print("Sedang memuat Model AI... Mohon tunggu.")
ai_detector = pipeline("image-classification", model="umm-maybe/AI-image-detector")
print("Model AI Siap!")

@app.get("/")
def read_root():
    return {"message": "Server AMANIN berjalan dan AI Siap!"}

@app.post("/api/detect")
async def detect_media(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        file_location = f"temp_uploads/{file.filename}"
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        score = 0
        
        # --- DETEKSI JENIS FILE (VIDEO vs GAMBAR) ---
        if file.content_type.startswith('video/'):
            print(f"Memproses Video: {file.filename}")
            
            # Membuka video menggunakan OpenCV
            cap = cv2.VideoCapture(file_location)
            fps = cap.get(cv2.CAP_PROP_FPS) # Mengambil info Frame Per Second
            
            frames_to_check = []
            frame_count = 0
            
            # Looping untuk membaca video
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Mengambil 1 frame setiap 1 detik
                # (Jika video 30fps, kita ambil frame ke 0, 30, 60, dst)
                if frame_count % int(fps) == 0:
                    # OpenCV menggunakan format warna BGR, AI kita butuh RGB
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    pil_img = Image.fromarray(rgb_frame)
                    frames_to_check.append(pil_img)
                    
                frame_count += 1
                
                # Batasi maksimal 10 detik (10 frame) pertama agar server tidak timeout/RAM penuh
                if len(frames_to_check) >= 10:
                    break
                    
            cap.release()

            # --- ANALISIS FRAME VIDEO DENGAN AI ---
            if len(frames_to_check) == 0:
                return {"status": "error", "message": "Gagal mengekstrak frame video."}
                
            total_score = 0
            for img in frames_to_check:
                ai_result = ai_detector(img)
                for res in ai_result:
                    if res['label'].lower() == 'artificial':
                        total_score += (res['score'] * 100)
            
            # Ambil nilai rata-rata dari semua frame yang dicek
            score = round(total_score / len(frames_to_check), 2)
            print(f"Rata-rata Skor Video: {score}%")

        else:
            # --- JIKA FILE ADALAH GAMBAR (Logika Lama) ---
            print(f"Memproses Gambar: {file.filename}")
            image = Image.open(file_location).convert("RGB")
            ai_result = ai_detector(image)
            
            for res in ai_result:
                if res['label'].lower() == 'artificial':
                    score = round(res['score'] * 100, 2)


        # --- LOGIKA STATUS PENCEGAHAN PENIPUAN ---
        if score > 75:
            final_status = "TERDETEKSI AI"
        elif score > 40:
            final_status = "HATI-HATI"
        else:
            final_status = "ASLI"
        # --- SIMPAN KE DATABASE ---
        new_detection = models.DetectionHistory(
            filename=file.filename,
            ai_probability=score,
            status=final_status
        )
        db.add(new_detection)
        db.commit()
        db.refresh(new_detection)
        
        return {
            "status": "success",
            "id": new_detection.id,
            "filename": new_detection.filename,
            "ai_probability": score,
            "result": final_status,
            "message": "Analisis selesai!"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Endpoint history tetap ada di bawah sini...
@app.get("/api/history")
def get_history(db: Session = Depends(get_db)):
    try:
        histories = db.query(models.DetectionHistory).order_by(models.DetectionHistory.id.desc()).all()
        return {"status": "success", "data": histories}
    except Exception as e:
        return {"status": "error", "message": str(e)}