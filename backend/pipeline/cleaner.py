from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd



def _load_fits(path: Path) -> pd.DataFrame:
    """Load a light curve from a FITS file and return time/flux columns."""
    try:
        import lightkurve as lk
    except ModuleNotFoundError as error:
        if error.name != "lightkurve":
            raise
        raise ValueError(
            "FITS support requires Lightkurve. Install requirements.txt or upload a CSV."
        ) from error

    lc = lk.read(path)
    lc = lc.remove_nans()

    df = pd.DataFrame(
        {
            "time": lc.time.value,
            "flux": lc.flux.value,
        }
    )
    return df


def _load_csv(path: Path) -> pd.DataFrame:
    """Load a light curve from a CSV file and map time/flux columns."""
    df = pd.read_csv(path)

    lower = {c.lower(): c for c in df.columns}

    time_candidates = ["time", "bjd", "jd", "t", "time_days"]
    flux_candidates = ["flux", "pdcsap_flux", "sap_flux", "counts", "intensity"]

    time_col = next((lower[c] for c in time_candidates if c in lower), None)
    flux_col = next((lower[c] for c in flux_candidates if c in lower), None)

    if time_col is None or flux_col is None:
        raise ValueError(
            f"Could not find time/flux columns in CSV. Columns found: {list(df.columns)}"
        )

    out = df[[time_col, flux_col]].rename(columns={time_col: "time", flux_col: "flux"})
    return out


def _detrend_flux(flux: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Return (normalised_flux, detrended_flux)."""
    finite = np.isfinite(flux)
    median_flux = np.median(flux[finite]) if np.any(finite) else 1.0

    if median_flux == 0 or not np.isfinite(median_flux):
        norm = flux.copy()
    else:
        norm = flux / median_flux

    # Rolling median trend (window scales with length but stays odd)
    n = len(norm)
    window = max(21, n // 50)
    if window % 2 == 0:
        window += 1

    trend = (
        pd.Series(norm)
        .rolling(window=window, center=True, min_periods=1)
        .median()
        .to_numpy()
    )

    if np.any(trend == 0):
        raise ValueError("Zero local median prevents flux normalization")
    detrended = norm / trend
    return norm, detrended


def load_and_clean_lightcurve(path: Path) -> pd.DataFrame:
    """
    Load a FITS or CSV light curve, clean it, and return a DataFrame with:

        time, flux, flux_norm, flux_clean
    """
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix in (".fits", ".fit"):
        df = _load_fits(path)
    elif suffix in (".csv", ".txt"):
        df = _load_csv(path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    # Basic cleaning
    df = df.apply(pd.to_numeric, errors="raise").sort_values("time", kind="stable")
    df = df.replace([np.inf, -np.inf], np.nan).dropna()

    if df.empty:
        raise ValueError("No finite time and flux samples")

    norm_flux, clean_flux = _detrend_flux(df["flux"].to_numpy())

    df["flux_norm"] = norm_flux
    df["flux_clean"] = clean_flux

    return df
