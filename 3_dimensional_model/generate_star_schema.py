'''
Skripta za generiranje dimenzijskog modela podataka -> star schema

U ovom koraku generiramo dimenzijski model podataka za
600k Fitness Exercise and Workout Program Dataset.
Skripta kreira samo shemu; punjenje podataka radi se kroz ETL.
'''

import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, BigInteger, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import sessionmaker, declarative_base

# Load environment variables from .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

# Define the database connection
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://postgres@localhost:5432/dw")
engine = create_engine(DATABASE_URL, echo=True)  # Enable echo to see the generated SQL statements in the console
Session = sessionmaker(bind=engine)
session = Session()  # Create a session to interact with the database
Base = declarative_base()  # Base class for our models


# Define Dimensional Model Tables
class DimProgram(Base):
    '''
    Dimenzija programa - opisni podaci o programu treninga.
    '''
    __tablename__ = 'dim_program'

    program_tk = Column(BigInteger, primary_key=True, autoincrement=True)
    version = Column(Integer)
    date_from = Column(DateTime)
    date_to = Column(DateTime)
    title = Column(String(255), index=True)
    description = Column(String(5000))
    level = Column(String(64))
    goal = Column(String(255))
    equipment = Column(String(100))
    program_length = Column(Float)
    time_per_workout = Column(Float)
    created = Column(DateTime)
    last_edit = Column(DateTime)


class DimSession(Base):
    '''
    Dimenzija sesije - kombinacija tjedna i dana unutar programa.
    '''
    __tablename__ = 'dim_session'

    session_tk = Column(BigInteger, primary_key=True, autoincrement=True)
    week = Column(Integer, nullable=False)
    day = Column(Integer, nullable=False)


class DimExercise(Base):
    '''
    Dimenzija vjezbe - opis pojedinacne vjezbe.
    '''
    __tablename__ = 'dim_exercise'

    exercise_tk = Column(BigInteger, primary_key=True, autoincrement=True)
    exercise_name = Column(String(255), nullable=False, index=True)


class FactWorkout(Base):
    '''
    Tablica činjenica treninga - granularnost je jedna vježba u jednoj sesiji programa.
    '''
    __tablename__ = 'fact_workout'

    fact_workout_tk = Column(BigInteger, primary_key=True, autoincrement=True)
    program_tk = Column(BigInteger, ForeignKey('dim_program.program_tk'))
    session_tk = Column(BigInteger, ForeignKey('dim_session.session_tk'))
    exercise_tk = Column(BigInteger, ForeignKey('dim_exercise.exercise_tk'))

    # Mjere (measures) iz 600k fitness dataseta
    number_of_exercises = Column(Float)
    sets = Column(Float)
    reps = Column(Float)
    intensity = Column(Float)


# Create Tables in the Database
Base.metadata.create_all(engine)

print("Dimensional model tables for 600k fitness dataset created successfully!")