from pathlib import Path

import pandas as pd

"""
2. Skripta za predprocesiranje skupa podataka

Predprocesiranje je prilagodeno skupu:
600k-fitness-exercise-and-workout-program-dataset/programs_detailed_boostcamp_kaggle.csv

Na temelju analize iz Checkpointa 1 radimo:
- pretvorbu datumskih stupaca iz stringa u datetime
- uklanjanje redaka s nedostajucim vrijednostima
- normalizaciju naziva stupaca (mala slova + donja crta)
- uklanjanje duplikata
- random podjelu skupa na 80:20
"""

# Odredivanje putanje do CSV datoteke
CSV_FILE_PATH = Path(
    "../600k-fitness-exercise-and-workout-program-dataset/programs_detailed_boostcamp_kaggle.csv"
)

# Odredivanje izlazne mape i datoteka
OUTPUT_DIR = Path("processed")
OUTPUT_80_PATH = OUTPUT_DIR / "programs_detailed_boostcamp_kaggle_PROCESSED.csv"
OUTPUT_20_PATH = OUTPUT_DIR / "programs_detailed_boostcamp_kaggle_PROCESSED_20.csv"


def main() -> None:
    # Ucitavanje CSV datoteke
    df = pd.read_csv(CSV_FILE_PATH, delimiter=",")
    print("CSV size before:", df.shape)

    # Pretvorba datumskih stupaca koji su u analizi bili prepoznati kao string
    for date_col in ["created", "last_edit"]:
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    # Uklanjanje redaka s nedostajucim vrijednostima
    df = df.dropna()

    # Normalizacija tekstualnih stupaca: uklanjanje vodecih i zavrsnih razmaka
    object_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in object_cols:
        df[col] = df[col].str.strip()

    # Normalizacija naziva stupaca
    df.columns = df.columns.str.lower().str.replace(" ", "_", regex=False)

    # Broj i uklanjanje duplikata
    duplicates = df.duplicated().sum()
    print(f"Number of duplicates before drop: {duplicates}")
    df = df.drop_duplicates()

    print("CSV size after:", df.shape)
    print(df.head())

    # Random dijeljenje skupa podataka na dva dijela 80:20
    df20 = df.sample(frac=0.2, random_state=1)
    df80 = df.drop(df20.index)

    print("CSV size 80:", df80.shape)
    print("CSV size 20:", df20.shape)

    # Spremanje predprocesiranog skupa podataka
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df80.to_csv(OUTPUT_80_PATH, index=False)
    df20.to_csv(OUTPUT_20_PATH, index=False)

    print(f"Saved 80% dataset to: {OUTPUT_80_PATH}")
    print(f"Saved 20% dataset to: {OUTPUT_20_PATH}")


if __name__ == "__main__":
    main()
