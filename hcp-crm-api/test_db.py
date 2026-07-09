from db import engine, Interaction, SessionLocal
from sqlalchemy import inspect
inspector = inspect(engine)
print("Tables:", inspector.get_table_names())

db = SessionLocal()
print("Interaction count:", db.query(Interaction).count())
db.close()
