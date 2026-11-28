import io
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import pandas as pd
from backend.pipeline.features import build_dip_features
from frontend.app import app


def fixture(dip):
    return "time,flux\n" + "".join(
        f"{i},{0.9 if dip and 40 <= i < 43 else 1.0}\n" for i in reversed(range(100))
    )


class PipelineTests(unittest.TestCase):
    def test_cli_catalog_and_features(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "signal.csv"
            for dip in (False, True):
                path.write_text(fixture(dip))
                subprocess.run([sys.executable, "-m", "backend.app", str(path),
                                "--output", tmp], check=True, capture_output=True)
                features = build_dip_features(Path(tmp) / "signal_dips.csv")
                self.assertEqual(len(features), int(dip))
                if dip:
                    self.assertAlmostEqual(features.depth.iloc[0], 0.1)
                    self.assertEqual(features.n_points.iloc[0], 3)

    def test_upload(self):
        client = app.test_client()
        for content, code in [(fixture(True), 200), ("time,flux\n1,0\n", 400)]:
            response = client.post("/", data={"file": (io.BytesIO(content.encode()), "input.csv")})
            self.assertEqual(response.status_code, code)
            if code == 200:
                self.assertTrue(pd.read_csv(io.BytesIO(response.data)).time.is_monotonic_increasing)
