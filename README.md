# JSON Cleaner

---
Upload raw or messy JSON to validate and reformat it. Pretty-print for readability or minify for size. Optionally sort object keys. Get back a downloadable file.

Features
---

- Validate JSON and return clear errors when invalid
- Pretty-format with consistent indentation (2 spaces)
- Minify output (no extra whitespace)
- Sort object keys alphabetically (optional)
- Accept JSON via raw body or form field
- Simple file-download API for easy integration

API Usage
---

Send a `POST` request to the `/process` endpoint with your JSON and optional formatting flags.

Example with `curl`:

```bash
curl -X POST "http://localhost:5001/process?pretty=true&minify=false&sort_keys=true" \
  -H "Content-Type: application/json" \
  -d '{"zebra":1,"alpha":2,"nested":{"y":2,"x":1}}' \
  -o formatted.json
```

Or send JSON in a form field:

```bash
curl -X POST "http://localhost:5001/process" \
  -F 'json={"name":"Alice","age":30}' \
  -o formatted.json
```

### Endpoint

- `POST /process`

### Request

- **Body** (choose one):
  - Raw JSON: `Content-Type: application/json` with JSON in the body
  - Form: field named `json` containing the JSON string
- **Query or form parameters** (all optional):
  - `pretty` (default: `true`) — pretty-print with indent 2
  - `minify` (default: `false`) — remove extra whitespace
  - `sort_keys` (default: `false`) — sort object keys alphabetically

Boolean options accept: `true`, `false`, `1`, `0`, `yes`, `no`, `on`, `off` (case-insensitive).

Maximum request size: 10 MB.

### Response

- On success: formatted JSON file returned as a download (`application/json`, filename `formatted.json`).
- On error: JSON with an `error` field and an appropriate HTTP status (e.g. 400 for invalid or missing input, 413 for payload too large).

### Health check

- `GET /` — returns `{"status": "JSON Cleaner API running"}`.
