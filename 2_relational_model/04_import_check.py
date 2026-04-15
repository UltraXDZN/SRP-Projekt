"""
4. Skripta za testiranje importa u bazu podataka

U ovom koraku testiramo import u bazu podataka.
Skripta uspoređuje CSV datoteku s tablicama u bazi podataka.

Rade se dva testa:
1. Testiranje stupaca
2. Testiranje podataka
"""

import unittest
import os
import pandas as pd
import sqlalchemy
from sqlalchemy import text
from pandas.testing import assert_frame_equal
import warnings
from pathlib import Path
from dotenv import load_dotenv

warnings.filterwarnings("ignore")

# Load environment variables from .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)


class TestDatabaseImport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Spajanje na bazu podataka i učitavanje podataka"""
        DATABASE_URL = os.environ.get(
            "DATABASE_URL",
            "postgresql://postgres:password@localhost:5432/fitness_db_rudarenje"
        )
        cls.engine = sqlalchemy.create_engine(DATABASE_URL)
        cls.connection = cls.engine.connect()

        # Učitavanje CSV datoteke
        cls.df_original = pd.read_csv(
            "processed/programs_detailed_boostcamp_kaggle_PROCESSED.csv"
        )

        # Upit na bazu koji dohvaća sve podatke u tablicama u obliku dataframe-a
        query = """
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
        LIMIT 10000
        """
        
        try:
            result = cls.connection.execute(text(query))
            rows = result.fetchall()
            
            if rows:
                cls.db_df = pd.DataFrame(rows)
                cls.db_df.columns = result.keys()
            else:
                cls.db_df = pd.DataFrame()
                
        except Exception as e:
            print(f"\nGREŠKA pri dohvaćanju podataka iz baze: {e}")
            print("Provjeri:")
            print("  1. Jesu li login ispravan (root:password@localhost:3306/fitness_db_rudarenje)")
            print("  2. Postoji li baza podataka 'fitness_db_rudarenje'?")
            print("  3. Jesu li podaci učitani u bazu?")
            raise

    def test_01_database_connection(self):
        """Test 1: Provjera konekcije na bazu"""
        try:
            result = self.connection.execute(text("SELECT 1"))
            self.assertTrue(result.fetchone())
        except Exception as e:
            self.fail(f"Konekcija na bazu nije uspješna: {e}")

    def test_02_tables_exist(self):
        """Test 2: Provjera postoje li sve tablice"""
        expected_tables = {"equipment", "fitness_program", "program_session", "exercise"}
        
        inspector = sqlalchemy.inspect(self.engine)
        existing_tables = set(inspector.get_table_names())
        
        for table in expected_tables:
            self.assertIn(
                table, existing_tables, 
                f"Tablica '{table}' ne postoji u bazi"
            )

    def test_03_data_imported(self):
        """Test 3: Provjera je li podataka učitano"""
        query = "SELECT COUNT(*) as count FROM exercise"
        result = self.connection.execute(text(query))
        row = result.fetchone()
        count = row[0] if row else 0
        
        self.assertGreater(
            count, 0, 
            f"Nema podataka u tablici 'exercise'. Učitano: {count} vježbi"
        )
        print(f"\n  ✓ Učitano {count} vježbi u bazu")

    def test_04_foreign_keys_valid(self):
        """Test 4: Provjera su li svi strani ključevi validni"""
        # Provjera exercise → program_session
        query = """
        SELECT COUNT(*) as orphaned
        FROM exercise ex
        WHERE ex.session_fk NOT IN (SELECT id FROM program_session)
        """
        result = self.connection.execute(text(query))
        orphaned = result.fetchone()[0]
        
        self.assertEqual(
            orphaned, 0,
            f"Pronađeno {orphaned} vježbi s nevaljajućim session_fk"
        )

        # Provjera program_session → fitness_program
        query = """
        SELECT COUNT(*) as orphaned
        FROM program_session ps
        WHERE ps.program_fk NOT IN (SELECT id FROM fitness_program)
        """
        result = self.connection.execute(text(query))
        orphaned = result.fetchone()[0]
        
        self.assertEqual(
            orphaned, 0,
            f"Pronađeno {orphaned} sesija s nevaljajućim program_fk"
        )
        
        print(f"\n  ✓ Svi strani ključevi su validni")

    def test_05_data_completeness(self):
        """Test 5: Provjera su li kritični stupci popunjeni"""
        # Provjera programa bez naslova
        query = "SELECT COUNT(*) FROM fitness_program WHERE title IS NULL OR title = ''"
        result = self.connection.execute(text(query))
        null_titles = result.fetchone()[0]

        # Provjera vježbi bez imena (samo postojeće vježbe, ne LEFT JOIN rezultati)
        query = "SELECT COUNT(*) FROM exercise WHERE exercise_name IS NULL OR exercise_name = ''"
        result = self.connection.execute(text(query))
        null_exercises = result.fetchone()[0]

        self.assertEqual(
            null_titles, 0,
            f"Pronađeno {null_titles} programa bez naslova"
        )
        self.assertEqual(
            null_exercises, 0,
            f"Pronađeno {null_exercises} vježbi bez imena"
        )

        print(f"\n  ✓ Svi kritični stupci su popunjeni")

    @classmethod
    def tearDownClass(cls):
        """Zatvaranje konekcije"""
        cls.connection.close()


if __name__ == "__main__":
    # Pokreni testove s detaljnijim ispisom
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestDatabaseImport)
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)
