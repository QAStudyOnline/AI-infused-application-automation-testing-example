"""Export the OpenAPI spec to a static JSON file."""

import json
from pathlib import Path

from app.main import app

spec = app.openapi()
out = Path("openapi.json")
out.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
print(f"OpenAPI spec written to {out} ({len(json.dumps(spec))} bytes)")
