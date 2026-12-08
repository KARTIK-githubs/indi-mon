"""Flask application for the INDIMON demo."""
from io import BytesIO
from pathlib import Path

from flask import Flask, abort, render_template, request, send_from_directory

from inference import IMAGE_BYTES, ImageInputError, predict

ROOT = Path(__file__).resolve().parent
SAMPLES = {
    "taj": ("sample-taj.jpg", "Taj Mahal", "Vidhi Grover", "https://commons.wikimedia.org/wiki/File:Front_of_Taj_Mahal.jpg"),
    "gate": ("sample-india-gate.jpg", "India Gate", "Keep learning new", "https://commons.wikimedia.org/wiki/File:India_gate_,new_delhi.jpg"),
    "shapes": ("sample-unknown.png", "Abstract pattern", "INDIMON demo fixture", None),
}
ASSETS = {"demo.css", "demo.js", *(sample[0] for sample in SAMPLES.values())}
app = Flask(__name__, template_folder=".", static_folder=None)
app.config.update(MAX_CONTENT_LENGTH=IMAGE_BYTES + 64 * 1024, MAX_FORM_PARTS=8)


def page(*, result=None, error=None, status=200):
    return render_template("index.html", samples=SAMPLES, result=result, error=error), status


@app.get("/assets/<name>")
def asset(name):
    if name not in ASSETS:
        abort(404)
    return send_from_directory(ROOT, name, max_age=3600)


@app.errorhandler(413)
def too_large(_error):
    return page(error="Choose a photo smaller than 4 MiB.", status=413)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return page()
    photo = request.files.get("photo")
    sample = request.form.get("sample")
    if sample in SAMPLES:
        source = ROOT / SAMPLES[sample][0]
    elif photo and photo.filename:
        content = photo.stream.read(IMAGE_BYTES + 1)
        if len(content) > IMAGE_BYTES:
            return too_large(None)
        source = BytesIO(content)
    else:
        return page(error="Choose a photo or try one of the examples.", status=400)
    try:
        return page(result=predict(source))
    except ImageInputError as exc:
        return page(error=str(exc), status=400)
    except (RuntimeError, OSError, ValueError):
        app.logger.exception("INDIMON inference unavailable")
        return page(error="The classifier is temporarily unavailable. Please try again shortly.", status=503)


@app.after_request
def response_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' blob:; object-src 'none'; "
        "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
    )
    if request.method == "POST":
        response.headers["Cache-Control"] = "no-store"
    return response


if __name__ == "__main__":
    app.run()
