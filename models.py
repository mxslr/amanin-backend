# File: backend/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base
import datetime

class DetectionHistory(Base):
    __tablename__ = "detections"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    ai_probability = Column(Float, default=0.0) # Skor kemungkinan AI (0.0 - 100.0)
    status = Column(String) # "REAL" atau "AI GENERATED"
    created_at = Column(DateTime, default=datetime.datetime.utcnow)