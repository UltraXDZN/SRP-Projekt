from pathlib import Path
import pandas as pd


def extract_sources(base_dir: Path) -> dict[str, pd.DataFrame]:
    data_dir = base_dir.parent / "600k-fitness-exercise-and-workout-program-dataset"
    detailed_path = data_dir / "programs_detailed_boostcamp_kaggle.csv"
    summary_path = data_dir / "program_summary.csv"

    if not detailed_path.exists():
        raise FileNotFoundError(f"Missing source file: {detailed_path}")
    if not summary_path.exists():
        raise FileNotFoundError(f"Missing source file: {summary_path}")

    detailed_df = pd.read_csv(detailed_path, low_memory=False)
    summary_df = pd.read_csv(summary_path, low_memory=False)

    return {
        "detailed": detailed_df,
        "summary": summary_df,
        "detailed_path": str(detailed_path),
        "summary_path": str(summary_path),
    }
