from pathlib import Path

from ..pipeline.cleaner import load_and_clean_lightcurve
from ..pipeline.detector import build_dip_catalog

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

CLEAN_DIR = DATA_DIR / "cleaned"
EXPORT_DIR = DATA_DIR / "exports"

def run_lightcurve_pipeline(input_path: Path, output: Path | None = None) -> dict[str, Path | int]:
    """
    Run the full pipeline on a single file.

    Returns a dict with:
        cleaned_csv, dip_catalog, n_points, n_dips
    """
    input_path = Path(input_path)

    df_clean = load_and_clean_lightcurve(input_path)
    clean_dir = output or CLEAN_DIR
    export_dir = output or EXPORT_DIR
    for directory in (clean_dir, export_dir):
        directory.mkdir(parents=True, exist_ok=True)
    stem = input_path.stem

    cleaned_path = clean_dir / f"{stem}_cleaned.csv"
    df_clean.to_csv(cleaned_path, index=False)

    dip_catalog = build_dip_catalog(df_clean)
    catalog_path = export_dir / f"{stem}_dips.csv"
    dip_catalog.to_csv(catalog_path, index=False)

    return {
        "cleaned_csv": cleaned_path,
        "dip_catalog": catalog_path,
        "n_points": len(df_clean),
        "n_dips": len(dip_catalog),
    }
