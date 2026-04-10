from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# --- PERBAIKANNYA ADA DI SINI ---
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,      # Mengecek apakah koneksi masih hidup sebelum dipakai
    pool_recycle=1800,       # Mendaur ulang koneksi secara paksa setiap 30 menit (1800 detik)
    pool_size=5,             # Batas jumlah koneksi siaga
    max_overflow=10          # Cadangan koneksi saat traffic sedang tinggi
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Fungsi untuk mengambil sesi database
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()