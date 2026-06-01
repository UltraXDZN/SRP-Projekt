-- =============================================================================
-- ETL VERIFIKACIJA (POSTGRES)
-- Projekt: 600k fitness dataset
-- Izvori:
--   1) programs_detailed_boostcamp_kaggle.csv
--   2) program_summary.csv
-- =============================================================================

\c dw

-- 1) Provjera da su staging tablice iz oba izvora napunjene
SELECT 'stg_programs_detailed' AS table_name, COUNT(*) AS row_count FROM stg_programs_detailed
UNION ALL
SELECT 'stg_program_summary', COUNT(*) FROM stg_program_summary
UNION ALL
SELECT 'dim_program', COUNT(*) FROM dim_program
UNION ALL
SELECT 'dim_session', COUNT(*) FROM dim_session
UNION ALL
SELECT 'dim_exercise', COUNT(*) FROM dim_exercise
UNION ALL
SELECT 'fact_workout', COUNT(*) FROM fact_workout;

-- 2) Provjera da nema izgubljenih podataka na granularnosti fact retka
--    valid source rows = detailed retci koji imaju title, exercise_name, week, day
WITH src AS (
    SELECT COUNT(*)::bigint AS cnt
    FROM stg_programs_detailed
    WHERE COALESCE(TRIM(title), '') <> ''
      AND COALESCE(TRIM(exercise_name), '') <> ''
      AND week IS NOT NULL
      AND day IS NOT NULL
), fct AS (
    SELECT COUNT(*)::bigint AS cnt
    FROM fact_workout
)
SELECT
    src.cnt AS valid_source_rows,
    fct.cnt AS fact_rows,
    (src.cnt - fct.cnt) AS difference
FROM src, fct;

-- 3) Provjera integriteta stranih kljuceva (orphan check)
SELECT 'missing_program_fk' AS check_name, COUNT(*) AS invalid_rows
FROM fact_workout f LEFT JOIN dim_program p ON f.program_tk = p.program_tk
WHERE p.program_tk IS NULL
UNION ALL
SELECT 'missing_session_fk', COUNT(*)
FROM fact_workout f LEFT JOIN dim_session s ON f.session_tk = s.session_tk
WHERE s.session_tk IS NULL
UNION ALL
SELECT 'missing_exercise_fk', COUNT(*)
FROM fact_workout f LEFT JOIN dim_exercise e ON f.exercise_tk = e.exercise_tk
WHERE e.exercise_tk IS NULL;

-- 4) Primjer BI pogleda za Tableau/PowerBI
CREATE OR REPLACE VIEW v_workout_analytics_etl AS
SELECT
    p.title AS program_title,
    p.level,
    p.goal,
    p.equipment,
    s.week,
    s.day,
    e.exercise_name,
    f.number_of_exercises,
    f.sets,
    f.reps,
    f.intensity
FROM fact_workout f
JOIN dim_program p ON f.program_tk = p.program_tk
JOIN dim_session s ON f.session_tk = s.session_tk
JOIN dim_exercise e ON f.exercise_tk = e.exercise_tk;

SELECT * FROM v_workout_analytics_etl LIMIT 10;
