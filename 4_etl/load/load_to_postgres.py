from sqlalchemy import text
import pandas as pd


def load_to_postgres(engine, transformed: dict):
    stg_detailed: pd.DataFrame = transformed["stg_detailed"]
    stg_summary: pd.DataFrame = transformed["stg_summary"]
    dim_program: pd.DataFrame = transformed["dim_program"]
    dim_session: pd.DataFrame = transformed["dim_session"]
    dim_exercise: pd.DataFrame = transformed["dim_exercise"]
    fact_workout: pd.DataFrame = transformed["fact_workout"]

    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS stg_programs_detailed AS
            SELECT * FROM (SELECT 1 AS _placeholder) s WHERE 1=0;
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS stg_program_summary AS
            SELECT * FROM (SELECT 1 AS _placeholder) s WHERE 1=0;
        """))

    stg_detailed.to_sql("stg_programs_detailed", engine, if_exists="replace", index=False)
    stg_summary.to_sql("stg_program_summary", engine, if_exists="replace", index=False)

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE fact_workout, dim_exercise, dim_session, dim_program RESTART IDENTITY CASCADE"))

    dim_program[[
        "program_tk", "version", "date_from", "date_to", "title", "description", "level", "goal", "equipment",
        "program_length", "time_per_workout", "created", "last_edit"
    ]].to_sql("dim_program", engine, if_exists="append", index=False)

    dim_session[["session_tk", "week", "day"]].to_sql("dim_session", engine, if_exists="append", index=False)
    dim_exercise[["exercise_tk", "exercise_name"]].to_sql("dim_exercise", engine, if_exists="append", index=False)

    fact_workout[[
        "fact_workout_tk", "program_tk", "session_tk", "exercise_tk", "number_of_exercises", "sets", "reps", "intensity"
    ]].to_sql("fact_workout", engine, if_exists="append", index=False)

    with engine.begin() as conn:
        conn.execute(text("SELECT setval(pg_get_serial_sequence('dim_program','program_tk'), COALESCE((SELECT MAX(program_tk) FROM dim_program),1), true)"))
        conn.execute(text("SELECT setval(pg_get_serial_sequence('dim_session','session_tk'), COALESCE((SELECT MAX(session_tk) FROM dim_session),1), true)"))
        conn.execute(text("SELECT setval(pg_get_serial_sequence('dim_exercise','exercise_tk'), COALESCE((SELECT MAX(exercise_tk) FROM dim_exercise),1), true)"))
        conn.execute(text("SELECT setval(pg_get_serial_sequence('fact_workout','fact_workout_tk'), COALESCE((SELECT MAX(fact_workout_tk) FROM fact_workout),1), true)"))
