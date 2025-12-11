from __future__ import annotations

from pathlib import Path
import argparse

from backend.pipeline.cleaner import clean_lightcurve
from backend.pipeline.detector import detect_dips


# backend/app.py

def main():
    parser = argparse.ArgumentParser(
        description="Run Stellar Atlas cleaning + dip detection on a local file."
    )
    parser.add_argument("input", help="Path to FITS or CSV light-curve file")
    args = parser.parse_args()

    input_path = Path(args.input)
    upload_name = input_path.name

    cleaned = clean_lightcurve(input_path, upload_name)
    dips = detect_dips(cleaned, upload_name)

    print(f"Cleaned CSV: {cleaned}")
    print(f"Dip catalog : {dips}")


if __name__ == "__main__":
    main()
