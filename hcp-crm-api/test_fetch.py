import os
from dotenv import load_dotenv
load_dotenv()
from db import SessionLocal, HCP
db = SessionLocal()
hcps = db.query(HCP).filter(HCP.name.ilike("%harsha%")).all()
print("Found hcps:", [(h.id, h.name) for h in hcps])
db.close()
