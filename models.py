from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Enum, Date, Boolean
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import datetime

Base = declarative_base()

# --- DEFINITIONS ---

# För att standardisera händelser (viktigt för AI-analys senare)
class EventType(str):
    GOAL = "GOAL"
    MISS = "MISS"
    SAVE = "SAVE"
    TURNOVER = "TURNOVER" # Tekniskt fel
    STEAL = "STEAL"
    BLOCK = "BLOCK"
    ASSIST = "ASSIST"
    PENALTY_CAUSED = "PENALTY_CAUSED"

# --- TABELLER ---

class Player(Base):
    __tablename__ = 'players'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    number = Column(Integer)
    position = Column(String) # V9, M6, MV etc.
    dob = Column(Date) # För åldersrelaterad analys
    
    # Relationer
    wellness_logs = relationship("WellnessLog", back_populates="player")
    events = relationship("Event", back_populates="player")

class Match(Base):
    __tablename__ = 'matches'
    
    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=datetime.datetime.utcnow)
    opponent = Column(String)
    location = Column(String) # Home/Away
    result = Column(String)
    video_path = Column(String) # Länk till videofilen för senare analys
    
    events = relationship("Event", back_populates="match")

class WellnessLog(Base):
    __tablename__ = 'wellness_logs'
    
    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey('players.id'))
    date = Column(Date, default=datetime.date.today)
    
    # Belastningsdata
    rpe = Column(Integer) # Rate of Perceived Exertion (1-10)
    duration_minutes = Column(Integer) # Träningslängd
    session_load = Column(Float) # rpe * duration (automatiskt beräknat senare)
    
    # Specifikt för damidrott & skadeprevention
    sleep_hours = Column(Float)
    menstrual_phase = Column(String) # Follicular, Ovulation, Luteal, Menstruation
    pain_level = Column(Integer) # Om någon har känningar (0-10)
    
    player = relationship("Player", back_populates="wellness_logs")

class Event(Base):
    __tablename__ = 'events'
    # Detta är hjärtat för taktisk analys
    
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey('matches.id'))
    player_id = Column(Integer, ForeignKey('players.id'))
    timestamp_video = Column(Float) # Sekunder in i videon (för att synka klipp)
    real_time = Column(DateTime)
    
    event_type = Column(String) # Från EventType-listan
    
    # Spatial data (Här kommer datorseendet in i Fas 2)
    start_x = Column(Float) # Var startade händelsen? (0-40m)
    start_y = Column(Float) # (0-20m)
    end_x = Column(Float)   # Var hamnade bollen? (Målet)
    end_y = Column(Float)
    
    metadata_json = Column(String) # Flexibelt fält för "skott_typ: underarm" eller "försvarare: 3"
    
    player = relationship("Player", back_populates="events")
    match = relationship("Match", back_populates="events")

# --- SETUP DATABAS ---
# Byt ut strängen nedan mot din lokala PostgreSQL-connection string
# Exempel: 'postgresql://user:password@localhost/handball_db'
# För nu kör vi SQLite (lokal fil) så du kan testa direkt utan server:
engine = create_engine('sqlite:///handball_coach.db') 

def init_db():
    Base.metadata.create_all(engine)
    print("Databasen och tabeller är skapade framgångsrikt.")

if __name__ == "__main__":
    init_db()
