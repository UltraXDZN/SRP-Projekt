# Checkpoint 2 - pretvorba dataseta u ER model

**Dataset:** 600K Fitness Exercise and Workout Program Dataset
- Izvor: Kaggle (Boostcamp)
- ~605,000 zapisa o vježbama i programima treninga
- 16 atributa


## ER Dijagram - Konceptualni Model

![ER Dijagram](image.png)

## Opis tablica i atributa

### 1. EQUIPMENT (Oprema)
Tablica koja sadrži vrste opreme potrebne za izvođenje programa treninga.

| Atribut | Tip | Opis | Zašto |
|---------|-----|------|-------|
| `id` | Integer (PK) | Jedinstveni identifikator opreme | Primarni ključ za referenciranje iz drugih tablica |
| `name` | String(100) | Naziv opreme (npr. "Garage Gym", "Full Gym", "Dumbbell Only", "At Home") | Kategorizacija programa po potrebnoj opremi omogućuje filtriranje programa |

### 2. FITNESS_PROGRAM (Program treninga)
Glavni entitet koji predstavlja cjelokupni program vježbanja s meta-podacima.

| Atribut | Tip | Opis | Zašto |
|---------|-----|------|-------|
| `id` | Integer (PK) | Jedinstveni identifikator programa | Primarni ključ za referenciranje iz tablica sesija |
| `title` | String(255) | Naziv programa (npr. "Weightlifting Mobility program") | Identifikacija programa za korisnike |
| `description` | String(5000) | Detaljan opis programa i njegovih ciljeva | Informativni tekst za korisnike o sadržaju programa |
| `program_length` | Float | Duljina programa u tjednima | Omogućuje planiranje i filtriranje po trajanju |
| `time_per_workout` | Float | Prosječno vrijeme trajanja jednog treninga (u minutama) | Pomaže korisnicima planirati vrijeme za vježbanje |
| `equipment_fk` | Integer (FK) | Strani ključ na tablicu equipment | Povezuje program s potrebnom opremom (normalizacija) |
| `created` | DateTime | Datum i vrijeme kreiranja programa | Praćenje kada je program stvoren |
| `last_edit` | DateTime | Datum i vrijeme zadnje izmjene | Praćenje ažurnosti programa |

### 3. PROGRAM_SESSION (Sesija programa)
Predstavlja jedinstvenu kombinaciju tjedna i dana unutar programa - jedna "trening sesija".

| Atribut | Tip | Opis | Zašto |
|---------|-----|------|-------|
| `id` | Integer (PK) | Jedinstveni identifikator sesije | Primarni ključ za referenciranje iz tablice vježbi |
| `program_fk` | Integer (FK) | Strani ključ na tablicu fitness_program | Povezuje sesiju s pripadajućim programom |
| `week` | Float | Redni broj tjedna u programu | Organizacija programa po tjednima |
| `day` | Float | Redni broj dana u tjednu | Organizacija treninga po danima unutar tjedna |

**Napomena:** Kombinacija (`program_fk`, `week`, `day`) čini logički jedinstvenu sesiju.

### 4. EXERCISE (Vježba)
Pojedinačna vježba koja se izvodi unutar jedne sesije programa.

| Atribut | Tip | Opis | Zašto |
|---------|-----|------|-------|
| `id` | Integer (PK) | Jedinstveni identifikator vježbe | Primarni ključ |
| `session_fk` | Integer (FK) | Strani ključ na tablicu program_session | Povezuje vježbu s pripadajućom sesijom |
| `exercise_name` | String(255) | Naziv vježbe (npr. "Knee-to-wall ankle dorsiflexion test") | Identifikacija konkretne vježbe za izvođenje |
| `sets` | Float | Broj serija vježbe | Definira volumen treninga |
| `reps` | Float | Broj ponavljanja po seriji (negativne vrijednosti označavaju vrijeme u sekundama) | Definira intenzitet i trajanje izvođenja |
| `intensity` | Float | Intenzitet vježbe (skala) | Regulacija težine/napora vježbe |
| `number_of_exercises` | Float | Ukupan broj vježbi u sesiji | Meta-podatak o veličini sesije |

---

## Veze između entiteta

1. **EQUIPMENT → FITNESS_PROGRAM** (1:N)
   - Jedna vrsta opreme može biti potrebna za više programa
   - Svaki program zahtijeva točno jednu vrstu opreme

2. **FITNESS_PROGRAM → PROGRAM_SESSION** (1:N)
   - Jedan program može imati više sesija (tjedan/dan kombinacija)
   - Svaka sesija pripada točno jednom programu

3. **PROGRAM_SESSION → EXERCISE** (1:N)
   - Jedna sesija može sadržavati više vježbi
   - Svaka vježba pripada točno jednoj sesiji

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
