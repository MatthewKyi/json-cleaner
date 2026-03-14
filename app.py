from flask import Flask, jsonify, request, send_file
import json
import os
from io import BytesIO

from flask_cors import CORS

app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10MB

if CORS is not None:
    CORS(app)


def _get_bool_option(name: str, default: bool) -> bool:
    value = request.args.get(name) or request.form.get(name)
    if value is None:
        return default
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes", "on")
    return bool(value)


def _get_json_input() -> tuple[dict | list | None, str | None]:
    raw: str | None = None

    if request.is_json:
        raw = request.get_data(as_text=True)
    else:
        raw = request.form.get("json")

    if not raw or not raw.strip():
        return None, "Missing input: provide JSON body or form field 'json'"

    try:
        data = json.loads(raw)
        return data, None
    except json.JSONDecodeError:
        return None, "Invalid JSON format"


@app.route("/")
def health():
    return jsonify({"status": "JSON Cleaner API running"})


@app.route("/process", methods=["POST"])
def process():
    pretty = _get_bool_option("pretty", True)
    minify = _get_bool_option("minify", False)
    sort_keys = _get_bool_option("sort_keys", False)

    data, err = _get_json_input()
    if err is not None:
        return jsonify({"error": err}), 400

    indent = 2 if (pretty and not minify) else None
    separators = (",", ":") if minify else None

    try:
        output = json.dumps(
            data,
            indent=indent,
            sort_keys=sort_keys,
            separators=separators,
            ensure_ascii=False,
        )
    except (TypeError, ValueError) as e:
        return jsonify({"error": f"JSON serialization failed: {e}"}), 400

    buffer = BytesIO(output.encode("utf-8"))
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/json",
        as_attachment=True,
        download_name="formatted.json",
    )


@app.errorhandler(413)
def request_entity_too_large(_):
    return jsonify({"error": "File too large"}), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)))
