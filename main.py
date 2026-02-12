from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
import models, schemas
from models import Player, WellnessLog, Event, engine, SessionLocal
from datetime import date, timedelta

# Skapa databastabellerna om de inte finns
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Handball Assistant Coach AI")

# Databas-hjälpare
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- ENDPOINTS ---

@app.post("/players/", response_model=schemas.PlayerCreate)
def create_player(player: schemas.PlayerCreate, db: Session = Depends(get_db)):
    db_player = Player(name=player.name, number=player.number, position=player.position, dob=player.dob)
    db.add(db_player)
    db.commit()
    db.refresh(db_player)
    return db_player

@app.post("/wellness/")
def log_wellness(log: schemas.WellnessLogCreate, db: Session = Depends(get_db)):
    # Beräkna Session Load (RPE * Tid)
    load = log.rpe * log.duration_minutes
    
    db_log = WellnessLog(
        player_id=log.player_id,
        date=log.date,
        rpe=log.rpe,
        duration_minutes=log.duration_minutes,
        session_load=load,
        sleep_hours=log.sleep_hours,
        menstrual_phase=log.menstrual_phase,
        pain_level=log.pain_level
    )
    db.add(db_log)
    db.commit()
    return {"status": "Wellness logged", "calculated_load": load}

# --- DEN AVANCERADE ANALYSEN ---

@app.get("/players/{player_id}/risk-analysis", response_model=schemas.PlayerStats)
def get_player_risk(player_id: int, db: Session = Depends(get_db)):
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    today = date.today()
    
    # Hämta data för Acute Load (7 dagar)
    week_ago = today - timedelta(days=7)
    acute_data = db.query(func.sum(WellnessLog.session_load)).filter(
        WellnessLog.player_id == player_id,
        WellnessLog.date >= week_ago
    ).scalar() or 0
    
    # Hämta data för Chronic Load (28 dagar)
    month_ago = today - timedelta(days=28)
    chronic_data = db.query(func.sum(WellnessLog.session_load)).filter(
        WellnessLog.player_id == player_id,
        WellnessLog.date >= month_ago
    ).scalar() or 0
    
    # Beräkna snitt
    acute_avg = acute_data / 7
    chronic_avg = chronic_data / 28
    
    # Beräkna ACWR (Acute:Chronic Workload Ratio)
    # Undvik division med noll
    if chronic_avg == 0:
        acwr = 0
    else:
        acwr = acute_avg / chronic_avg
        
    # Bedöm Risk
    risk = "LOW"
    if acwr > 1.5:
        risk = "HIGH (Danger Zone)"
    elif acwr > 1.3:
        risk = "MODERATE (Watch out)"
    elif acwr < 0.8:
        risk = "UNDERTRAINING"

    return {
        "name": player.name,
        "acute_load": round(acute_avg, 1),
        "chronic_load": round(chronic_avg, 1),
        "acwr": round(acwr, 2),
        "injury_risk": risk
    }
