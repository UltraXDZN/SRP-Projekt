-- =============================================================================
-- DIMENZIJSKI MODEL (FITNESS) - VERIFIKACIJA I ANALITICKI UPITI
-- =============================================================================

\c dw

\dt

-- =============================================================================
-- 1. VERIFIKACIJA TABLICA
-- =============================================================================

SELECT 'dim_program' AS table_name, COUNT(*) AS row_count FROM dim_program
UNION ALL
SELECT 'dim_session', COUNT(*) FROM dim_session
UNION ALL
SELECT 'dim_exercise', COUNT(*) FROM dim_exercise
UNION ALL
SELECT 'fact_workout', COUNT(*) FROM fact_workout;

-- =============================================================================
-- 2. OSNOVNA ANALITIKA
-- =============================================================================

-- Distribucija zapisa po razini tezine programa
SELECT
    COALESCE(p.level, 'UNKNOWN') AS level,
    COUNT(*) AS exercise_rows
FROM fact_workout f
JOIN dim_program p ON f.program_tk = p.program_tk
GROUP BY COALESCE(p.level, 'UNKNOWN')
ORDER BY exercise_rows DESC;

-- Top 10 ciljeva s najvise vjezbi
SELECT
    COALESCE(p.goal, 'UNKNOWN') AS goal,
    COUNT(*) AS exercise_rows,
    ROUND(AVG(f.intensity), 2) AS avg_intensity
FROM fact_workout f
JOIN dim_program p ON f.program_tk = p.program_tk
GROUP BY COALESCE(p.goal, 'UNKNOWN')
ORDER BY exercise_rows DESC
LIMIT 10;

-- Prosjecan volumen po sesiji (sets * reps)
SELECT
    s.week,
    s.day,
    ROUND(AVG(COALESCE(f.sets, 0) * COALESCE(f.reps, 0)), 2) AS avg_session_volume,
    COUNT(*) AS exercise_rows
FROM fact_workout f
JOIN dim_session s ON f.session_tk = s.session_tk
GROUP BY s.week, s.day
ORDER BY s.week, s.day;

-- Top 10 najcescih vjezbi
SELECT
    e.exercise_name,
    COUNT(*) AS appearances,
    ROUND(AVG(f.intensity), 2) AS avg_intensity,
    ROUND(AVG(f.sets), 2) AS avg_sets,
    ROUND(AVG(f.reps), 2) AS avg_reps
FROM fact_workout f
JOIN dim_exercise e ON f.exercise_tk = e.exercise_tk
GROUP BY e.exercise_name
ORDER BY appearances DESC
LIMIT 10;

-- =============================================================================
-- 3. NAPREDNI UPIT (WINDOW FUNCTION)
-- =============================================================================

-- Rangiranje opreme po prosjecnoj intenzivnosti
SELECT
    equipment,
    avg_intensity,
    RANK() OVER (ORDER BY avg_intensity DESC) AS intensity_rank
FROM (
    SELECT
        COALESCE(p.equipment, 'UNKNOWN') AS equipment,
        AVG(f.intensity) AS avg_intensity
    FROM fact_workout f
    JOIN dim_program p ON f.program_tk = p.program_tk
    GROUP BY COALESCE(p.equipment, 'UNKNOWN')
) equipment_stats
ORDER BY intensity_rank, equipment;

-- =============================================================================
-- 4. VIEW ZA BI ALATE
-- =============================================================================

CREATE OR REPLACE VIEW v_workout_analytics AS
SELECT
    p.title AS program_title,
    p.level,
    p.goal,
    p.equipment,
    p.program_length,
    p.time_per_workout,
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

SELECT * FROM v_workout_analytics LIMIT 10;

-- =============================================================================
-- 5. KPI SAZETAK
-- =============================================================================

SELECT 'Total Workout Rows' AS metric, COUNT(*)::numeric AS value FROM fact_workout
UNION ALL
SELECT 'Avg Intensity', ROUND(AVG(intensity)::numeric, 2) FROM fact_workout
UNION ALL
SELECT 'Avg Sets', ROUND(AVG(sets)::numeric, 2) FROM fact_workout
UNION ALL
SELECT 'Avg Reps', ROUND(AVG(reps)::numeric, 2) FROM fact_workout;