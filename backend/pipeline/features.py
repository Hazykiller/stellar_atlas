from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


# backend/pipeline/features.py

def build_dip_features(dip_catalog_path: Path) -> pd.DataFrame:
    """
    Very small feature set based on the dip catalog:
      - depth
      - log duration
      - n_points
    """
    dips = pd.read_csv(dip_catalog_path)
    duration = dips["end_time"] - dips["start_time"]
    return pd.DataFrame({
        "depth": 1 - dips["min_flux"],
        "log_duration": np.log(duration + 1e-6),
        "n_points": dips["n_points"],
    })
