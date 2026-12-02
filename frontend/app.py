from io import BytesIO
import os
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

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

if __package__ in (None, ""):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.utils.helpers import run_lightcurve_pipeline

ALLOWED_EXTENSIONS = {".fits", ".fit", ".csv", ".txt"}

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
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

        safe_name = secure_filename(file.filename)
        if not allowed_file(safe_name):
            return "Invalid filename", 400
        with TemporaryDirectory() as directory:
            saved_path = Path(directory) / safe_name
            file.save(saved_path)
            try:
                result = run_lightcurve_pipeline(saved_path, Path(directory))
            except (OSError, ValueError) as error:
                return render_template("index.html", input_error=str(error)), 400

            download = BytesIO()
            with ZipFile(download, "w", compression=ZIP_DEFLATED) as bundle:
                for key in ("cleaned_csv", "dip_catalog"):
                    table = result[key]
                    bundle.write(table, arcname=table.name)
            download.seek(0)
            return send_file(
                download, as_attachment=True,
                download_name=f"{saved_path.stem}_stellar_atlas.zip",
                mimetype="application/zip",
            )

    return render_template("index.html")


if __name__ == "__main__":
    app.run()
