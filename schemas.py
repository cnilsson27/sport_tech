from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime

# --- INPUT SCHEMAS (Vad coachen/spelaren skickar in) ---

class PlayerCreate(BaseModel):
    name: str
    number: int
    position: str
    dob: date

class WellnessLogCreate(BaseModel):
    player_id: int
    date: date
    rpe: int             # Skala 1-10
    duration_minutes: int
    sleep_hours: float
    menstrual_phase: Optional[str] = "Follicular" # Default om ej angivet
    pain_level: int = 0

class EventCreate(BaseModel):
    match_id: int
    player_id: int
    event_type: str
    timestamp_video: float
    x_coord: float
    y_coord: float

# --- OUTPUT SCHEMAS (Vad systemet svarar) ---

class PlayerStats(BaseModel):
    name: str
    acute_load: float   # Senaste 7 dagarna
    chronic_load: float # Senaste 28 dagarna
    acwr: float         # Skaderisk-index
    injury_risk: str    # "LOW", "MODERATE", "HIGH"
    
    class Config:
        orm_mode = True
