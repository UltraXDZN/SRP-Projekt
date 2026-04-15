"""
Load 600k fitness dataset into dimensional model tables.

This script populates:
- dim_program
- dim_session
- dim_exercise
- fact_workout

Data source is ONLY:
../600k-fitness-exercise-and-workout-program-dataset/programs_detailed_boostcamp_kaggle.csv
"""

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


BASE_DIR = Path(__file__).parent
RAW_CSV_PATH = (
    BASE_DIR.parent
    / "600k-fitness-exercise-and-workout-program-dataset"
    / "programs_detailed_boostcamp_kaggle.csv"
)


def build_program_key(df: pd.DataFrame) -> pd.Series:
    created = pd.to_datetime(df["created"], errors="coerce").astype(str)
    last_edit = pd.to_datetime(df["last_edit"], errors="coerce").astype(str)

    return (
        df["title"].fillna("").astype(str).str.strip()
        + "||"
        + df["description"].fillna("").astype(str).str.strip()
        + "||"
        + df["level"].fillna("").astype(str).str.strip()
        + "||"
        + df["goal"].fillna("").astype(str).str.strip()
        + "||"
        + df["equipment"].fillna("").astype(str).str.strip()
        + "||"
        + df["program_length"].fillna("").astype(str)
        + "||"
        + df["time_per_workout"].fillna("").astype(str)
        + "||"
        + created
        + "||"
        + last_edit
    )


def build_session_key(df: pd.DataFrame) -> pd.Series:
    return df["week"].astype(str) + "||" + df["day"].astype(str)


def build_exercise_key(df: pd.DataFrame) -> pd.Series:
    return df["exercise_name"].fillna("").astype(str).str.strip().str.lower()


def main() -> None:
    env_path = BASE_DIR / ".env"
    load_dotenv(dotenv_path=env_path)

    database_url = os.environ.get("DATABASE_URL", "postgresql://postgres@localhost:5432/dw")
    engine = create_engine(database_url, echo=False)

    if not RAW_CSV_PATH.exists():
        raise FileNotFoundError(f"CSV not found: {RAW_CSV_PATH}")

    print(f"Reading CSV: {RAW_CSV_PATH}")
    df = pd.read_csv(RAW_CSV_PATH, low_memory=False)
    print(f"Raw shape: {df.shape}")

    df.columns = df.columns.str.lower().str.strip().str.replace(" ", "_", regex=False)

    required_columns = [
        "title",
        "description",
        "level",
        "goal",
        "equipment",
        "program_length",
        "time_per_workout",
        "week",
        "day",
        "number_of_exercises",
        "exercise_name",
        "sets",
        "reps",
        "intensity",
        "created",
        "last_edit",
    ]
    missing = sorted(set(required_columns) - set(df.columns))
    if missing:
        raise ValueError(f"Missing required CSV columns: {missing}")

    # Normalize text and numeric/date types used by dimension/fact tables.
    text_cols = ["title", "description", "level", "goal", "equipment", "exercise_name"]
    for col in text_cols:
        df[col] = df[col].fillna("").astype(str).str.strip()

    numeric_cols = [
        "program_length",
        "time_per_workout",
        "week",
        "day",
        "number_of_exercises",
        "sets",
        "reps",
        "intensity",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["created"] = pd.to_datetime(df["created"], errors="coerce")
    df["last_edit"] = pd.to_datetime(df["last_edit"], errors="coerce")

    # Required grain columns for fact table.
    df = df[(df["title"] != "") & (df["exercise_name"] != "")]
    df = df.dropna(subset=["week", "day"])

    df["week"] = df["week"].round().astype(int)
    df["day"] = df["day"].round().astype(int)

    df["program_key"] = build_program_key(df)
    df["session_key"] = build_session_key(df)
    df["exercise_key"] = build_exercise_key(df)

    dim_program = (
        df[
            [
                "program_key",
                "title",
                "description",
                "level",
                "goal",
                "equipment",
                "program_length",
                "time_per_workout",
                "created",
                "last_edit",
            ]
        ]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    dim_program["program_tk"] = dim_program.index + 1
    dim_program["version"] = 1
    dim_program["date_from"] = pd.Timestamp("1900-01-01")
    dim_program["date_to"] = pd.Timestamp("9999-12-31")

    dim_session = df[["session_key", "week", "day"]].drop_duplicates().reset_index(drop=True)
    dim_session["session_tk"] = dim_session.index + 1

    dim_exercise = (
        df[["exercise_key", "exercise_name"]].drop_duplicates().reset_index(drop=True)
    )
    dim_exercise["exercise_tk"] = dim_exercise.index + 1

    fact = df[
        [
            "program_key",
            "session_key",
            "exercise_key",
            "number_of_exercises",
            "sets",
            "reps",
            "intensity",
        ]
    ].copy()

    fact = fact.merge(dim_program[["program_key", "program_tk"]], on="program_key", how="left")
    fact = fact.merge(dim_session[["session_key", "session_tk"]], on="session_key", how="left")
    fact = fact.merge(dim_exercise[["exercise_key", "exercise_tk"]], on="exercise_key", how="left")

    fact = fact.dropna(subset=["program_tk", "session_tk", "exercise_tk"])
    fact["program_tk"] = fact["program_tk"].astype(int)
    fact["session_tk"] = fact["session_tk"].astype(int)
    fact["exercise_tk"] = fact["exercise_tk"].astype(int)
    fact = fact.reset_index(drop=True)
    fact["fact_workout_tk"] = fact.index + 1

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE fact_workout, dim_exercise, dim_session, dim_program RESTART IDENTITY CASCADE"))

    dim_program[
        [
            "program_tk",
            "version",
            "date_from",
            "date_to",
            "title",
            "description",
            "level",
            "goal",
            "equipment",
            "program_length",
            "time_per_workout",
            "created",
            "last_edit",
        ]
    ].to_sql("dim_program", engine, if_exists="append", index=False)

    dim_session[["session_tk", "week", "day"]].to_sql(
        "dim_session", engine, if_exists="append", index=False
    )

    dim_exercise[["exercise_tk", "exercise_name"]].to_sql(
        "dim_exercise", engine, if_exists="append", index=False
    )

    fact[
        [
            "fact_workout_tk",
            "program_tk",
            "session_tk",
            "exercise_tk",
            "number_of_exercises",
            "sets",
            "reps",
            "intensity",
        ]
    ].to_sql("fact_workout", engine, if_exists="append", index=False)

    with engine.begin() as conn:
        conn.execute(
            text(
                "SELECT setval(pg_get_serial_sequence('dim_program', 'program_tk'), "
                "COALESCE((SELECT MAX(program_tk) FROM dim_program), 1), true)"
            )
        )
        conn.execute(
            text(
                "SELECT setval(pg_get_serial_sequence('dim_session', 'session_tk'), "
                "COALESCE((SELECT MAX(session_tk) FROM dim_session), 1), true)"
            )
        )
        conn.execute(
            text(
                "SELECT setval(pg_get_serial_sequence('dim_exercise', 'exercise_tk'), "
                "COALESCE((SELECT MAX(exercise_tk) FROM dim_exercise), 1), true)"
            )
        )
        conn.execute(
            text(
                "SELECT setval(pg_get_serial_sequence('fact_workout', 'fact_workout_tk'), "
                "COALESCE((SELECT MAX(fact_workout_tk) FROM fact_workout), 1), true)"
            )
        )

    print("Load complete.")
    print(f"dim_program rows : {len(dim_program):,}")
    print(f"dim_session rows : {len(dim_session):,}")
    print(f"dim_exercise rows: {len(dim_exercise):,}")
    print(f"fact_workout rows: {len(fact):,}")


if __name__ == "__main__":
    main()
