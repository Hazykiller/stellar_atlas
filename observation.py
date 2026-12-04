"""Render results for the specified archived Kepler long-cadence observation."""
import hashlib
from pathlib import Path
import sys

import matplotlib.pyplot as plt
from backend.pipeline.cleaner import load_and_clean_lightcurve
from backend.pipeline.detector import build_dip_catalog

EXPECTED = "1c944c1735a13739a7e3098bbd02ce021e6c3a529257f6c0c79252208a865ea1"


def render(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Input checksum differs from the archived observation")
    data = load_and_clean_lightcurve(path)
    dips = build_dip_catalog(data)
    out = Path(__file__).parent / "docs"
    out.mkdir(exist_ok=True)
    dips.to_csv(out / "kepler-dips.csv", index=False)
    fig, axes = plt.subplots(3, 1, figsize=(9, 7), layout="constrained")
    for ax in axes:
        ax.plot(data.time, data.flux_clean, ".", markersize=2, color="#345b78")
        ax.set_ylabel("Relative flux")
        for event in dips.itertuples():
            ax.axvspan(event.start_time, event.end_time, alpha=.25, color="#da7b21")
    for ax, event in zip(axes[1:], dips.itertuples()):
        ax.set_xlim(event.start_time - .5, event.end_time + .5)
        ax.set_title(f"Candidate {event.dip_id} · {event.n_points} consecutive samples")
    axes[0].set_title("KIC 11904151 · Kepler long-cadence photometry")
    axes[-1].set_xlabel("Kepler time (BJD − 2454833, days)")
    fig.savefig(out / "kepler-dips.png", dpi=150)
    print(f"{len(data)} finite samples; {len(dips)} candidate intervals")


if __name__ == "__main__":
    render(Path(sys.argv[1]))
