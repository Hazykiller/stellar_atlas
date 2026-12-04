# Stellar Atlas

Which consecutive measurements in a stellar light curve fall unusually far below their local baseline? Stellar Atlas exports cleaned photometry and a catalog of candidate intervals for inspection.

![Kepler light curve and expanded candidate intervals](docs/kepler-dips.png)

## Method

The CLI and Flask upload form share one pipeline. CSV input supplies a time and flux column. Lightkurve reads FITS light curves. Finite samples are sorted in time and divided by their median flux. A centered rolling median estimates the local trend with at least 21 samples and an odd window of roughly 2% of the series. The detector groups at least three adjacent samples below the median detrended flux minus three population standard deviations. Its output records start, end, minimum relative flux and count. Feature extraction derives fractional depth and log duration in the input time units.

## Reproduce the archived observation

Use Python 3.12 in a virtual environment. From the repository root run

```sh
python -m pip install -r requirements.txt matplotlib
curl -fLo observation.fits https://archive.stsci.edu/missions/kepler/lightcurves/0119/011904151/kplr011904151-2009259160929_llc.fits
python -m backend.app observation.fits --output results
python observation.py observation.fits
python -m unittest -v
```

The figure script checks the SHA-256 digest before processing. For KIC 11904151 the run retained 4,070 samples and flagged two intervals spanning 7 and 13 samples. The [measured catalog](docs/kepler-dips.csv) accompanies the figure. Time is in days relative to BJD 2454833. The example uses the flux series selected by Lightkurve's Kepler reader and its default quality mask.

For CSV only, install `requirements-core.txt` and run `python -m backend.app input.csv --output results`. Start the local upload form with `python -m frontend.app`. Uploaded files are processed in temporary directories. The browser downloads a ZIP containing the cleaned series and dip catalog. The CLI saves both as separate CSVs.

## Interpretation

Threshold crossings alone cannot establish planetary origin. Stellar variability and instrumental artifacts can produce dips. Adjacency is defined by row order, so a candidate can bridge a gap. Injection–recovery experiments stratified by cadence and depth would quantify completeness before extending this detector to survey work.

## Sources

Kepler mission light curve, Mikulski Archive for Space Telescopes (archive URL above). FITS reading uses the [Lightkurve project](https://lightkurve.github.io/lightkurve/).

## Implementation flow

```mermaid
flowchart TD
    C["CLI input"] --> P["Finite samples, sorted by time"]
    W["Temporary web upload"] --> P
    P --> T["Rolling-median detrending"]
    T --> A["Cleaned CSV"]
    T --> B["Threshold runs"]
    B --> D["Dip catalog"]
```
