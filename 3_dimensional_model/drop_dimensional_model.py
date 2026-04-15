'''
Skripta za brisanje dimenzijskog modela podataka

Ova skripta briše sve tablice dimenzijskog modela iz baze podataka.
Korisno tijekom razvoja za resetiranje i ponovno kreiranje modela.
'''

import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load environment variables from .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

# Define the database connection
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://postgres@localhost:5432/dw")
engine = create_engine(DATABASE_URL, echo=True)

# Drop both legacy (sales) and current (fitness) dimensional-model objects.
OBJECTS_TO_DROP = [
	# Views
	"DROP VIEW IF EXISTS v_workout_analytics CASCADE",
	"DROP VIEW IF EXISTS v_sales_analytics CASCADE",
	# Fitness model
	"DROP TABLE IF EXISTS fact_workout CASCADE",
	"DROP TABLE IF EXISTS dim_exercise CASCADE",
	"DROP TABLE IF EXISTS dim_session CASCADE",
	"DROP TABLE IF EXISTS dim_program CASCADE",
]

with engine.begin() as conn:
	for ddl in OBJECTS_TO_DROP:
		conn.execute(text(ddl))

print("All dimensional-model tables/views dropped (fitness + legacy sales).")