"""Flask backend: connects the web page to the LogStream pipeline."""
import os
import tempfile

from flask import Flask, jsonify, render_template, request

import logstream as ls

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # reject uploads over 50 MB


@app.route("/")
def home():
    """Serve the web page."""
    return render_template("index.html")


@app.route("/api/memory")
def memory():
    """Return list vs generator size."""
    return jsonify(ls.memory_sizes())


@app.route("/api/search", methods=["POST"])
def search():
    """Run the pipeline on the uploaded log file."""
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify(error="Please choose a log file."), 400
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "log.txt")
        f.save(p)
        codes = ls.first_20(p)
        ok = ls.verify(p)
    return jsonify(codes=codes, count=len(codes), verified=ok)


@app.errorhandler(413)
def too_big(_):
    """Friendly message for oversized uploads."""
    return jsonify(error="File is too large (max 50 MB)."), 413


if __name__ == "__main__":
    app.run(debug=True)