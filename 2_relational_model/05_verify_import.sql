-- 5. Ručna provjera unosa podataka u bazu podataka
-- 
-- Output selecta mora u potpunosti odgovarati csv podacima iz datoteke
-- Koristi ovaj SQL za ručnu provjeru importa u bazu podataka
-- 
-- PostgreSQL verzija

-- ============================================================================
-- OSNOVNA PROVJERA
-- ============================================================================

\c fitness_db_rudarenje

SELECT current_database();

-- Provjera su li sve tablice kreirane
\dt

-- Provjera broja redaka po tablici
SELECT 
    'equipment' AS table_name, COUNT(*) AS row_count FROM equipment
UNION ALL
SELECT 
    'fitness_program', COUNT(*) FROM fitness_program
UNION ALL
SELECT 
    'program_session', COUNT(*) FROM program_session
UNION ALL
SELECT 
    'exercise', COUNT(*) FROM exercise;

-- ============================================================================
-- DETALJNA PROVJERA PODATAKA
-- ============================================================================

-- Provjera 1: Pregled fitness programa s vezanom opremom
SELECT 
    fp.id,
    fp.title,
    fp.description,
    fp.program_length,
    fp.time_per_workout,
    e.name AS equipment,
    fp.created,
    fp.last_edit
FROM fitness_program fp
LEFT JOIN equipment e ON fp.equipment_fk = e.id
LIMIT 10;

-- Provjera 2: Pregled program sesija (week/day kombinacije)
SELECT 
    ps.id,
    ps.program_fk,
    fp.title AS program_title,
    ps.week,
    ps.day
FROM program_session ps
INNER JOIN fitness_program fp ON ps.program_fk = fp.id
LIMIT 20;

-- Provjera 3: Pregled vježbi s hijerarhijom
SELECT 
    fp.id AS program_id,
    fp.title AS program_title,
    ps.week,
    ps.day,
    ex.exercise_name,
    ex.sets,
    ex.reps,
    ex.intensity,
    ex.number_of_exercises
FROM exercise ex
INNER JOIN program_session ps ON ex.session_fk = ps.id
INNER JOIN fitness_program fp ON ps.program_fk = fp.id
ORDER BY fp.id, ps.week, ps.day, ex.id
LIMIT 100;

-- Provjera 4: Kompletniji query s ALL informacijama
SELECT 
    fp.title,
    fp.description,
    fp.program_length,
    fp.time_per_workout,
    e.name AS equipment,
    ps.week,
    ps.day,
    ex.exercise_name,
    ex.sets,
    ex.reps,
    ex.intensity,
    ex.number_of_exercises,
    fp.created,
    fp.last_edit
FROM fitness_program fp
LEFT JOIN equipment e ON fp.equipment_fk = e.id
LEFT JOIN program_session ps ON fp.id = ps.program_fk
LEFT JOIN exercise ex ON ps.id = ex.session_fk
ORDER BY fp.id, ps.week, ps.day, ex.id
LIMIT 100;

-- ============================================================================
-- STATISTIKA PROVJERA
-- ============================================================================

-- Provjera 5: Broj jedinstvenih vrijednosti
SELECT 
    (SELECT COUNT(DISTINCT id) FROM equipment) AS unique_equipment,
    (SELECT COUNT(DISTINCT id) FROM fitness_program) AS unique_programs,
    (SELECT COUNT(DISTINCT id) FROM program_session) AS unique_sessions,
    (SELECT COUNT(DISTINCT id) FROM exercise) AS total_exercises;

-- Provjera 6: Provjera za NULL vrijednosti
SELECT 
    'fitness_program.title' AS field, COUNT(*) AS null_count
    FROM fitness_program WHERE title IS NULL
UNION ALL
SELECT 
    'fitness_program.description', COUNT(*)
    FROM fitness_program WHERE description IS NULL
UNION ALL
SELECT 
    'exercise.exercise_name', COUNT(*)
    FROM exercise WHERE exercise_name IS NULL
UNION ALL
SELECT 
    'exercise.sets', COUNT(*)
    FROM exercise WHERE sets IS NULL;

-- Provjera 7: Provjera stranih ključeva
-- Vježbe bez valjane sesije
SELECT COUNT(*) AS orphaned_exercises
FROM exercise ex
WHERE ex.session_fk NOT IN (SELECT id FROM program_session);

-- Sesije bez valjane programa
SELECT COUNT(*) AS orphaned_sessions
FROM program_session ps
WHERE ps.program_fk NOT IN (SELECT id FROM fitness_program);

-- Program bez opreme
SELECT COUNT(*) AS programs_without_equipment
FROM fitness_program fp
WHERE fp.equipment_fk IS NULL;

-- ============================================================================
-- DETALJNA ANALIZA (za validaciju)
-- ============================================================================

-- Analiza 1: Broj vježbi po programu
SELECT 
    fp.title,
    COUNT(ex.id) AS total_exercises,
    COUNT(DISTINCT ps.week) AS weeks,
    COUNT(DISTINCT ps.day) AS days
FROM fitness_program fp
LEFT JOIN program_session ps ON fp.id = ps.program_fk
LEFT JOIN exercise ex ON ps.id = ex.session_fk
GROUP BY fp.id, fp.title
ORDER BY total_exercises DESC
LIMIT 20;

-- Analiza 2: Raspodjela vježbi po opremama
SELECT 
    e.name AS equipment,
    COUNT(DISTINCT fp.id) AS program_count,
    COUNT(ex.id) AS total_exercises
FROM fitness_program fp
LEFT JOIN equipment e ON fp.equipment_fk = e.id
LEFT JOIN program_session ps ON fp.id = ps.program_fk
LEFT JOIN exercise ex ON ps.id = ex.session_fk
GROUP BY e.id, e.name
ORDER BY total_exercises DESC;

-- Analiza 3: Raspodjela intenziteta vježbi
SELECT 
    ROUND(intensity, 1) AS intensity_level,
    COUNT(*) AS count
FROM exercise
WHERE intensity IS NOT NULL
GROUP BY ROUND(intensity, 1)
ORDER BY intensity_level ASC;

-- Analiza 4: Raspodjela setova i repsa
SELECT 
    ROUND(sets, 1) AS set_count,
    ROUND(AVG(reps), 1) AS avg_reps,
    COUNT(*) AS exercise_count
FROM exercise
WHERE sets IS NOT NULL
GROUP BY ROUND(sets, 1)
ORDER BY set_count ASC;
