from __future__ import annotations

from pathlib import Path
import argparse

if __package__ in (None, ""):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.utils.helpers import run_lightcurve_pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Run Stellar Atlas cleaning + dip detection on a local file."
    )
    parser.add_argument("input", help="Path to FITS or CSV light-curve file")
    parser.add_argument("--output", type=Path, help="Directory for result tables")
    args = parser.parse_args()
    try:
        result = run_lightcurve_pipeline(Path(args.input), args.output)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Input error: {error}\n")
    print(f"Cleaned CSV: {result['cleaned_csv']}")
    print(f"Dip catalog: {result['dip_catalog']}")


if __name__ == "__main__":
    main()
