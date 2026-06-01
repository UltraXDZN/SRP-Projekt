import pandas as pd


TEXT_COLS = ["title", "description", "level", "goal", "equipment", "exercise_name"]


def _norm_cols(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = out.columns.str.lower().str.strip().str.replace(" ", "_", regex=False)
    return out


def _program_key(df: pd.DataFrame) -> pd.Series:
    created = pd.to_datetime(df["created"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S").fillna("")
    last_edit = pd.to_datetime(df["last_edit"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S").fillna("")
    title = df["title"].fillna("").astype(str).str.strip().str.lower()
    return title + "||" + created + "||" + last_edit


def transform_sources(detailed_raw: pd.DataFrame, summary_raw: pd.DataFrame) -> dict[str, pd.DataFrame | int]:
    detailed = _norm_cols(detailed_raw)
    summary = _norm_cols(summary_raw)

    required_detailed = {
        "title", "description", "level", "goal", "equipment", "program_length", "time_per_workout",
        "week", "day", "number_of_exercises", "exercise_name", "sets", "reps", "intensity", "created", "last_edit"
    }
    required_summary = {
        "title", "description", "level", "goal", "equipment", "program_length", "time_per_workout",
        "total_exercises", "created", "last_edit"
    }
    if missing := sorted(required_detailed - set(detailed.columns)):
        raise ValueError(f"Detailed source missing columns: {missing}")
    if missing := sorted(required_summary - set(summary.columns)):
        raise ValueError(f"Summary source missing columns: {missing}")

    for col in TEXT_COLS:
        if col in detailed.columns:
            detailed[col] = detailed[col].fillna("").astype(str).str.strip()
        if col in summary.columns:
            summary[col] = summary[col].fillna("").astype(str).str.strip()

    for col in ["program_length", "time_per_workout", "week", "day", "number_of_exercises", "sets", "reps", "intensity"]:
        detailed[col] = pd.to_numeric(detailed[col], errors="coerce")

    for col in ["program_length", "time_per_workout", "total_exercises"]:
        summary[col] = pd.to_numeric(summary[col], errors="coerce")

    detailed["created"] = pd.to_datetime(detailed["created"], errors="coerce")
    detailed["last_edit"] = pd.to_datetime(detailed["last_edit"], errors="coerce")
    summary["created"] = pd.to_datetime(summary["created"], errors="coerce")
    summary["last_edit"] = pd.to_datetime(summary["last_edit"], errors="coerce")

    detailed["program_key"] = _program_key(detailed)
    summary["program_key"] = _program_key(summary)

    summary_program = (
        summary[["program_key", "description", "level", "goal", "equipment", "program_length", "time_per_workout"]]
        .drop_duplicates(subset=["program_key"])
        .set_index("program_key")
    )

    for col in ["description", "level", "goal", "equipment"]:
        detailed[col] = detailed[col].where(detailed[col] != "", detailed["program_key"].map(summary_program[col]))
    for col in ["program_length", "time_per_workout"]:
        detailed[col] = detailed[col].fillna(detailed["program_key"].map(summary_program[col]))

    valid = detailed[(detailed["title"] != "") & (detailed["exercise_name"] != "")].copy()
    valid = valid.dropna(subset=["week", "day"])
    valid["week"] = valid["week"].round().astype(int)
    valid["day"] = valid["day"].round().astype(int)
    valid["exercise_key"] = valid["exercise_name"].str.lower().str.strip()
    valid["session_key"] = valid["week"].astype(str) + "||" + valid["day"].astype(str)

    detailed_programs = valid[["program_key", "title", "description", "level", "goal", "equipment", "program_length", "time_per_workout", "created", "last_edit"]].drop_duplicates()
    summary_programs = summary[["program_key", "title", "description", "level", "goal", "equipment", "program_length", "time_per_workout", "created", "last_edit"]].drop_duplicates()
    dim_program = pd.concat([detailed_programs, summary_programs], ignore_index=True).drop_duplicates(subset=["program_key"]).reset_index(drop=True)
    dim_program["program_tk"] = dim_program.index + 1
    dim_program["version"] = 1
    dim_program["date_from"] = pd.Timestamp("1900-01-01")
    dim_program["date_to"] = pd.Timestamp("9999-12-31")

    dim_session = valid[["session_key", "week", "day"]].drop_duplicates().reset_index(drop=True)
    dim_session["session_tk"] = dim_session.index + 1

    dim_exercise = (
        valid[["exercise_key", "exercise_name"]]
        .sort_values(["exercise_key", "exercise_name"])
        .drop_duplicates(subset=["exercise_key"], keep="first")
        .reset_index(drop=True)
    )
    dim_exercise["exercise_tk"] = dim_exercise.index + 1

    fact = valid[["program_key", "session_key", "exercise_key", "number_of_exercises", "sets", "reps", "intensity"]].copy()
    fact = fact.merge(dim_program[["program_key", "program_tk"]], on="program_key", how="left")
    fact = fact.merge(dim_session[["session_key", "session_tk"]], on="session_key", how="left")
    fact = fact.merge(dim_exercise[["exercise_key", "exercise_tk"]], on="exercise_key", how="left")

    if fact[["program_tk", "session_tk", "exercise_tk"]].isna().any().any():
        raise ValueError("Fact foreign-key mapping failed; found NULL surrogate keys.")

    fact["program_tk"] = fact["program_tk"].astype(int)
    fact["session_tk"] = fact["session_tk"].astype(int)
    fact["exercise_tk"] = fact["exercise_tk"].astype(int)
    fact = fact.reset_index(drop=True)
    fact["fact_workout_tk"] = fact.index + 1

    return {
        "stg_detailed": detailed,
        "stg_summary": summary,
        "dim_program": dim_program,
        "dim_session": dim_session,
        "dim_exercise": dim_exercise,
        "fact_workout": fact,
        "valid_source_rows": len(valid),
    }
