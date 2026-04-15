# Checkpoint 3 - Dimenzijski model podataka (Star Schema)

**Dataset:** 600K Fitness Exercise and Workout Program Dataset
- Izvor: Kaggle (Boostcamp)
- Datoteke: `programs_detailed_boostcamp_kaggle.csv`, `program_summary.csv`
- Ovaj model koristi iskljucivo fitness podatke (nema Cognos/Sales entiteta)

## Star schema (fitness)

![alt text](image.png)


## Opis tablica i atributa

### 1. DIM_PROGRAM
Opisni podaci o programu treninga.

| Atribut | Tip | Opis |
|---------|-----|------|
| `program_tk` | BigInteger (PK) | Surogatni kljuc programa |
| `version`, `date_from`, `date_to` | SCD Type 2 | Praćenje promjena kroz vrijeme |
| `title`, `description` | String | Naziv i opis programa |
| `level`, `goal`, `equipment` | String | Kategorije i cilj programa |
| `program_length`, `time_per_workout` | Float | Trajanje i vrijeme treninga |
| `created`, `last_edit` | DateTime | Vrijeme kreiranja i zadnje izmjene |

### 2. DIM_SESSION
Jedinstvena kombinacija tjedna i dana treninga.

| Atribut | Tip | Opis |
|---------|-----|------|
| `session_tk` | BigInteger (PK) | Surogatni kljuc sesije |
| `week`, `day` | Integer | Pozicija treninga u programu |

### 3. DIM_EXERCISE
Jedinstvene vjezbe iz dataseta.

| Atribut | Tip | Opis |
|---------|-----|------|
| `exercise_tk` | BigInteger (PK) | Surogatni kljuc vjezbe |
| `exercise_name` | String(255) | Naziv vjezbe |

### 4. FACT_WORKOUT
Centralna fact tablica, granularnost: jedna vjezba u jednoj sesiji programa.

| Atribut | Tip | Opis |
|---------|-----|------|
| `fact_workout_tk` | BigInteger (PK) | Jedinstveni identifikator retka |
| `program_tk` | BigInteger (FK) | Veza na `dim_program` |
| `session_tk` | BigInteger (FK) | Veza na `dim_session` |
| `exercise_tk` | BigInteger (FK) | Veza na `dim_exercise` |
| `number_of_exercises`, `sets`, `reps`, `intensity` | Float | Mjere za analizu volumena i intenziteta |

## Implementacija

**Baza:** PostgreSQL

**Konfiguracija:** `.env`

```bash
DATABASE_URL=postgresql://postgres@localhost:5432/dw
```

**Skripte:**
1. [Generiranje dimenzijskog modela](generate_star_schema.py)
2. [Brisanje dimenzijskog modela](drop_dimensional_model.py)
3. [Ucitaj podatke u star schemu](load_fitness_star_schema.py)
4. [Analiticki upiti](provjera.sql)

**Pokretanje:**

```bash
# Kreiranje fitness dimenzijskog modela
python generate_star_schema.py

# Ucitavanje podataka iz 600k fitness CSV-a
python load_fitness_star_schema.py

# Verifikacija i analitika
psql -U postgres -d dw -f provjera.sql

# Brisanje tablica
python drop_dimensional_model.py
```