# Vjezbe4_ETL (PostgreSQL, vlastiti fitness dataset)

## Sto je isporuceno

- Punjenje skladista podataka iz **2 izvora** (oba CSV izvora)
- ETL pipeline (`extract -> transform -> load`) u folderu `4_etl/`
- Verifikacija unosa i provjera da nema izgubljenih podataka (`4_etl/provjera.sql`)
- BI view `v_workout_analytics_etl` spreman za Tableau / Power BI

## Pokretanje

```bash
cd /home/jc/Faks/SRP-Projekt

# (opcionalno) kreiraj star schema ako nije kreirana
/home/jc/Faks/SRP-Projekt/venv/bin/python 3_dimensional_model/generate_star_schema.py

# ETL
/home/jc/Faks/SRP-Projekt/venv/bin/python 4_etl/main.py

# provjera
psql -U postgres -d dw -f 4_etl/provjera.sql
```

## OBAVEZNO - Tableau EDU licenca
Ako planiras raditi vizualizaciju u Tableau-u, koristi **Tableau Education** licencu (student/edu).
