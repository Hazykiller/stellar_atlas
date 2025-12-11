"""
This module is reserved for future ML models which will use the dip catalog
as training data. For now it only contains a small helper.
"""

from pathlib import Path
import pandas as pd


def load_dip_catalog(path: Path) -> pd.DataFrame:
    """Load a dip catalog CSV into a DataFrame."""
    return pd.read_csv(path)
