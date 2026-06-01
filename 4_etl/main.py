import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine

from extract.extract_sources import extract_sources
from transform.transform_fitness import transform_sources
from load.load_to_postgres import load_to_postgres


def main() -> None:
    base_dir = Path(__file__).parent
    env_path = base_dir.parent / "3_dimensional_model" / ".env"
    load_dotenv(dotenv_path=env_path)

    database_url = os.environ.get("DATABASE_URL", "postgresql://postgres@localhost:5432/dw")
    engine = create_engine(database_url, echo=False)

    extracted = extract_sources(base_dir)
    transformed = transform_sources(extracted["detailed"], extracted["summary"])
    load_to_postgres(engine, transformed)

    print("✅ ETL complete")
    print(f"Source 1 (detailed) rows : {len(extracted['detailed']):,}")
    print(f"Source 2 (summary) rows  : {len(extracted['summary']):,}")
    print(f"Valid source rows used   : {transformed['valid_source_rows']:,}")
    print(f"dim_program rows         : {len(transformed['dim_program']):,}")
    print(f"dim_session rows         : {len(transformed['dim_session']):,}")
    print(f"dim_exercise rows        : {len(transformed['dim_exercise']):,}")
    print(f"fact_workout rows        : {len(transformed['fact_workout']):,}")


if __name__ == "__main__":
    main()
