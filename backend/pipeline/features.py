from __future__ import annotations

from pathlib import Path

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
    if dips.empty:
        return dips  # nothing to do

    dips["duration"] = dips["t_end"] - dips["t_start"]
    dips["log_duration"] = (dips["duration"] + 1e-6).apply(lambda x: float(pd.np.log(x)))
    feats = dips[["depth", "log_duration", "n_points"]].copy()
    return feats
