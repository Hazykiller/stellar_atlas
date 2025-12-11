from typing import List

import numpy as np
import pandas as pd


def build_dip_catalog(
    df: pd.DataFrame,
    time_col: str = "time",
    flux_col: str = "flux_clean",
    sigma: float = 3.0,
    min_points: int = 3,
) -> pd.DataFrame:
    """
    Identify simple flux dips using a sigma threshold.

    Returns a table with one row per dip:
        dip_id, start_time, end_time, min_flux, n_points
    """
    flux = df[flux_col].to_numpy()
    time = df[time_col].to_numpy()

    median = np.nanmedian(flux)
    std = np.nanstd(flux)
    threshold = median - sigma * std

    mask = flux < threshold

    dips: List[dict] = []
    in_dip = False
    start_idx = 0

    for i, flag in enumerate(mask):
        if flag and not in_dip:
            in_dip = True
            start_idx = i
        elif not flag and in_dip:
            end_idx = i - 1
            _append_dip(dips, start_idx, end_idx, time, flux, min_points)
            in_dip = False

    # Handle dip running to the end
    if in_dip:
        end_idx = len(flux) - 1
        _append_dip(dips, start_idx, end_idx, time, flux, min_points)

    return pd.DataFrame(dips)


def _append_dip(
    dips: List[dict],
    start_idx: int,
    end_idx: int,
    time: np.ndarray,
    flux: np.ndarray,
    min_points: int,
) -> None:
    """Add a dip segment if it is long enough."""
    length = end_idx - start_idx + 1
    if length < min_points:
        return

    segment = flux[start_idx : end_idx + 1]
    dips.append(
        {
            "dip_id": len(dips) + 1,
            "start_time": float(time[start_idx]),
            "end_time": float(time[end_idx]),
            "min_flux": float(segment.min()),
            "n_points": int(length),
        }
    )
