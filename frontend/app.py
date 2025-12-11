# ---- add this at the very top of frontend/app.py (temporary helper) ----
import sys
from pathlib import Path

# Add the project root (one level above this file) to python path
project_root = Path(__file__).resolve().parents[1]  # stellar_atlas/
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
# ------------------------------------------------------------------------

from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    send_file,
    flash,
)
from werkzeug.utils import secure_filename

from backend.utils.helpers import run_lightcurve_pipeline, RAW_DIR

ALLOWED_EXTENSIONS = {".fits", ".fit", ".csv", ".txt"}

app = Flask(__name__)
app.config["SECRET_KEY"] = "replace-this-with-a-random-string"
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB


def allowed_file(filename: str) -> bool:
    return "." in filename and Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files.get("file")
        if not file or file.filename == "":
            flash("Please choose a file.")
            return redirect(url_for("index"))

        if not allowed_file(file.filename):
            flash("Unsupported file type. Please upload a FITS or CSV file.")
            return redirect(url_for("index"))

        RAW_DIR.mkdir(parents=True, exist_ok=True)

        safe_name = secure_filename(file.filename)
        saved_path = RAW_DIR / safe_name
        file.save(saved_path)

        result = run_lightcurve_pipeline(saved_path)
        cleaned_csv = result["cleaned_csv"]

        return send_file(
            cleaned_csv,
            as_attachment=True,
            download_name=Path(cleaned_csv).name,
            mimetype="text/csv",
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
