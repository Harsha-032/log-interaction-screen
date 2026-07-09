import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

# Read from .env
DATABASE_URL = os.environ.get("DATABASE_URL")

# If DATABASE_URL isn't set, try to construct it from Neon's standard PG variables
if not DATABASE_URL:
    pg_user = os.environ.get("PGUSER")
    pg_password = os.environ.get("PGPASSWORD")
    pg_host = os.environ.get("PGHOST")
    pg_db = os.environ.get("PGDATABASE")
    pg_ssl = os.environ.get("PGSSLMODE", "require")
    
    if pg_user and pg_password and pg_host and pg_db:
        DATABASE_URL = f"postgresql://{pg_user}:{pg_password}@{pg_host}:5432/{pg_db}?sslmode={pg_ssl}"
    else:
        # Fallback for local testing if nothing is provided
        DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/crm"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class HCP(Base):
    __tablename__ = "hcps"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    specialty = Column(String)
    location = Column(String)

class Material(Base):
    __tablename__ = "materials"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)

class Interaction(Base):
    __tablename__ = "interactions"
    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String)
    interaction_type = Column(String)
    date = Column(String)
    time = Column(String)
    attendees = Column(String)
    topics = Column(String)
    materials = Column(String)
    samples = Column(String)
    sentiment = Column(String)
    outcomes = Column(String)
    follow_up = Column(String)

Base.metadata.create_all(bind=engine)

def init_db():
    db = SessionLocal()
    if db.query(HCP).count() == 0:
        db.add_all([
            HCP(name="Dr. Chen", specialty="Oncology", location="New York City"),
            HCP(name="Dr. Martinez", specialty="Cardiology", location="Boston"),
            HCP(name="Dr. O'Connor", specialty="Neurology", location="San Francisco"),
        ])
        db.add_all([
            Material(name="Product X Efficacy Brochure", description="Brochure detailing Product X efficacy"),
            Material(name="OncoRoot Phase III PDF", description="Phase III trial results for OncoRoot"),
            Material(name="CardioPlus Samples", description="Samples for CardioPlus"),
        ])
        db.commit()
    db.close()

init_db()
