import os
from dotenv import load_dotenv
load_dotenv()
from db import SessionLocal, HCP
db = SessionLocal()
hcps = db.query(HCP).filter(HCP.name.ilike("%%")).all()
print("Found hcps:", len(hcps))
db.close()
