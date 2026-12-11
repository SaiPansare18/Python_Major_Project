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
    """Run the pipeline on an uploaded log, or on a generated sample log."""
    f = request.files.get("file")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "log.txt")
        if f and f.filename:
            f.save(p)
        else:
            try:
                n = int(request.form.get("lines", 1000))
            except ValueError:
                return jsonify(error="Number of lines must be a whole number."), 400
            if not 0 <= n <= 1000000:
                return jsonify(error="Number of lines must be between 0 and 1,000,000."), 400
            ls.make_log(p, n)
        codes = ls.first_20(p)
    return jsonify(codes=codes, count=len(codes))


@app.route("/api/tests")
def tests():
    """Run the typical, boundary and invalid tests."""
    return jsonify(ls.run_tests())


@app.errorhandler(413)
def too_big(_):
    """Friendly message for oversized uploads."""
    return jsonify(error="File is too large (max 50 MB)."), 413


if __name__ == "__main__":
    app.run(debug=True)
