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
    if not np.isfinite(sigma) or sigma <= 0 or not isinstance(min_points, int) or min_points < 1:
        raise ValueError("Require positive sigma and a positive integer min_points")
    flux = df[flux_col].to_numpy()
    time = df[time_col].to_numpy()

    median = np.nanmedian(flux)
    std = np.nanstd(flux)
    threshold = median - sigma * std

    # Zero padding closes intervals that touch the first or last sample.
    below = (flux < threshold).astype(int)
    transitions = np.diff(below, prepend=0, append=0)
    starts = np.flatnonzero(transitions == 1)
    stops = np.flatnonzero(transitions == -1)
    dips = []
    for start, stop in zip(starts, stops):
        length = int(stop - start)
        if length >= min_points:
            dips.append({
                "dip_id": len(dips) + 1,
                "start_time": float(time[start]),
                "end_time": float(time[stop - 1]),
                "min_flux": float(flux[start:stop].min()),
                "n_points": length,
            })
    return pd.DataFrame(dips, columns=["dip_id", "start_time", "end_time", "min_flux", "n_points"])
