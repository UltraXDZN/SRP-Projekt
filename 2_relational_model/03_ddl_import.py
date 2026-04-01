"""
3. Skripta za stvaranje sheme i import podataka u bazu podataka

Predprocesiranje je prilagođeno skupu: programs_detailed_boostcamp_kaggle_PROCESSED.csv

U ovom koraku stvaramo shemu baze podataka i importiramo podatke u bazu podataka.
"""

import pandas as pd
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, insert, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime

# Load environment variables from .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)


# Putanja do predprocesirane CSV datoteke
CSV_FILE_PATH = "processed/programs_detailed_boostcamp_kaggle_PROCESSED.csv"

# Učitavanje CSV datoteke u dataframe
df = pd.read_csv(CSV_FILE_PATH, delimiter=",")
print(f"CSV size: {df.shape}")  # Print dataset size
print(df.head())  # Preview first few rows

# Database Connection
Base = declarative_base()


# Definiranje sheme baze podataka
# ==============================================================================

class Equipment(Base):
    __tablename__ = "equipment"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)


class FitnessProgram(Base):
    __tablename__ = "fitness_program"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    description = Column(String(5000), nullable=True)  # Povećano s 2000 na 5000
    program_length = Column(Float, nullable=True)
    time_per_workout = Column(Float, nullable=True)
    equipment_fk = Column(Integer, ForeignKey("equipment.id"), nullable=True)
    created = Column(DateTime, nullable=True)
    last_edit = Column(DateTime, nullable=True)


class ProgramSession(Base):
    __tablename__ = "program_session"
    id = Column(Integer, primary_key=True, autoincrement=True)
    program_fk = Column(Integer, ForeignKey("fitness_program.id"), nullable=False)
    week = Column(Float, nullable=False)
    day = Column(Float, nullable=False)


class Exercise(Base):
    __tablename__ = "exercise"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_fk = Column(Integer, ForeignKey("program_session.id"), nullable=False)
    exercise_name = Column(String(255), nullable=False)
    sets = Column(Float, nullable=True)
    reps = Column(Float, nullable=True)
    intensity = Column(Float, nullable=True)
    number_of_exercises = Column(Float, nullable=True)


# ==============================================================================
# RAD S BAZOM
# ==============================================================================

# Spajanje na bazu podataka
# Učitaj iz .env ili environment varijable
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/fitness_db_rudarenje"
)
engine = create_engine(DATABASE_URL, echo=False)

print("=" * 60)
print("KORAK 1: Spajam se na bazu...")
try:
    with engine.connect() as conn:
        print("✓ Uspješno spojen na bazu!")
except Exception as e:
    print(f"✗ Greška pri spajanju: {e}")
    print("  Provjeri kredencijale, ime baze i MySQLd.")
    exit(1)

print("\nKORAK 2: Brišem postojeće tablice...")
Base.metadata.drop_all(engine)
print("✓ Tablice obrisane")

print("\nKORAK 3: Kreiram nove tablice...")
Base.metadata.create_all(engine)
print("✓ Tablice kreirane")

print("\nKORAK 4: Tablice kreirane, provjera...")
from sqlalchemy import inspect

inspector = inspect(engine)
tables = inspector.get_table_names()
print(f"Tablice u bazi: {tables}")
print("=" * 60)

Session = sessionmaker(bind=engine)  # Stvaranje sesije
session = Session()  # Otvori novu sesiju

# ==============================================================================
# UVOZ PODATAKA
# ==============================================================================

print("\nKORAK 5: Započeto učitavanje podataka...")

# **1. Umetanje opreme**
print("\n  1. Učitavanje opreme...")
equipments = df[["equipment"]].drop_duplicates().rename(columns={"equipment": "name"})
equipment_list = [{"name": row["name"]} for _, row in equipments.iterrows()]
session.execute(insert(Equipment), equipment_list)
session.commit()

equipment_map = {e.name: e.id for e in session.query(Equipment).all()}
print(f"    ✓ {len(equipment_map)} jedinstvene opreme učitane")

# **2. Umetanje fitness programa**
print("\n  2. Učitavanje fitness programa...")
programs = df[
    ["title", "description", "program_length", "time_per_workout", "equipment", "created", "last_edit"]
].drop_duplicates()

programs["equipment_fk"] = programs["equipment"].map(equipment_map)
programs = programs.drop(columns=["equipment"])
programs_list = [
    {str(k): v for k, v in row.items()} 
    for row in programs.to_dict(orient="records")
]
session.execute(insert(FitnessProgram), programs_list)
session.commit()

program_map = {
    (p.title, str(p.created) if p.created else None): p.id for p in session.query(FitnessProgram).all()
}
print(f"    ✓ {len(program_map)} jedinstvenih programa učitano")

# **3. Umetanje program sesija (week + day kombinacije)**
print("\n  3. Učitavanje program sesija...")
program_sessions = df[["title", "week", "day", "created"]].drop_duplicates()

# Mapiraj u ID-eve programa (created kao string za matching)
program_sessions["program_fk"] = program_sessions.apply(
    lambda row: program_map.get((row["title"], str(row["created"]) if pd.notna(row["created"]) else None)), axis=1
)

# Ukloni retke gdje mapiranje nije uspjelo
program_sessions = program_sessions.dropna(subset=["program_fk"])
program_sessions["program_fk"] = program_sessions["program_fk"].astype(int)
program_sessions = program_sessions[["program_fk", "week", "day"]].drop_duplicates()

sessions_list = [
    {str(k): v for k, v in row.items()} 
    for row in program_sessions.to_dict(orient="records")
]
session.execute(insert(ProgramSession), sessions_list)
session.commit()

session_map = {}
for ps in session.query(ProgramSession).all():
    session_map[(ps.program_fk, ps.week, ps.day)] = ps.id

print(f"    ✓ {len(session_map)} jedinstvenih sesija učitano")

# **4. Umetanje vježbi**
print("\n  4. Učitavanje vježbi...")
exercises = df[
    ["title", "week", "day", "created", "exercise_name", "sets", "reps", "intensity", "number_of_exercises"]
].copy()

# Mapiraj u ID-eve sesija (created kao string za matching)
exercises["session_fk"] = exercises.apply(
    lambda row: session_map.get((program_map.get((row["title"], str(row["created"]) if pd.notna(row["created"]) else None)), row["week"], row["day"])),
    axis=1,
)

# Ukloni retke gdje mapiranje nije uspjelo
exercises = exercises.dropna(subset=["session_fk"])
exercises["session_fk"] = exercises["session_fk"].astype(int)

exercises = exercises[
    ["session_fk", "exercise_name", "sets", "reps", "intensity", "number_of_exercises"]
]

exercises_list = [
    {str(k): v for k, v in row.items()} 
    for row in exercises.to_dict(orient="records")
]
session.execute(insert(Exercise), exercises_list)
session.commit()

print(f"    ✓ {len(exercises_list)} vježbi učitano")

print("\n" + "=" * 60)
print("✓ Svi podaci uspješno učitani u bazu!")
print("=" * 60)

# Ispis statistike
print(f"\nStatistika:")
print(f"  - Opreme      : {len(equipment_map)}")
print(f"  - Programi    : {len(program_map)}")
print(f"  - Sesije      : {len(session_map)}")
print(f"  - Vježbe      : {len(exercises_list)}")

session.close()
