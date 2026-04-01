# Checkpoint 2 - pretvorba dataseta u ER model

**Dataset:** 600K Fitness Exercise and Workout Program Dataset
- Izvor: Kaggle (Boostcamp)
- ~605,000 zapisa o vježbama i programima treninga
- 16 atributa

---

## ER Dijagram - Konceptualni Model

![ER Dijagram](image.png)

**Entiteti:**
1. **EQUIPMENT** - Vrste opreme (Garage Gym, Full Gym, Dumbbell Only, At Home)
2. **FITNESS_PROGRAM** - Programi treninga s meta-podacima
3. **PROGRAM_SESSION** - Sesije (kombinacija tjedan + dan)
4. **EXERCISE** - Pojedinačne vježbe

---

## Implementacija
**Baza:** PostgreSQL

**Alati:**
- Python + SQLAlchemy (ORM)
- pandas za transformaciju podataka (ETL)

**Konfiguracija:**

Postavi environment varijablu za bazu podataka (opcionalno):

```bash
export DATABASE_URL="postgresql://postgres:password@localhost:5432/fitness_db_rudarenje"
```

Ili koristi default kredencijale (postgres:password@localhost:5432).

**Skripte:**
1. [Transformacija i čišćenje podataka](02_preprocess_data.py)
2. [Kreiranje sheme + import podataka](03_ddl_import.py)
3. [Automatski testovi](04_import_check.py)
4. [SQL validacija](05_verify_import.sql)

SQL pokrećemo pomoću:

```bash
PGPASSWORD=password psql -U postgres -d fitness_db_rudarenje -f 05_verify_import.sql
```

Potrebno je instalirati python pakete iz `requirements.txt`-a
