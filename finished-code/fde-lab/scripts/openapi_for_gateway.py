import json
import sys
from pathlib import Path

from fde_lab.api import app

NAMES = {("/claims", "post"): "create_claim", ("/claims/{claim_id}", "get"): "get_claim"}
HELP = {"create_claim": "Save a new claim. Use it only when you have every field.", "get_claim": "Get one claim by its ID, such as C-1001."}

spec = app.openapi()
spec["servers"] = [{"url": sys.argv[1].rstrip("/")}]
spec["paths"] = {path: {verb: {**spec["paths"][path][verb], "operationId": name, "description": HELP[name]}} for (path, verb), name in NAMES.items()}
Path("../UnderwritingAgent/claims-openapi.json").write_text(json.dumps(spec, indent=1))
Path("../UnderwritingAgent/claims-target.json").write_text(json.dumps({
    "name": "claims-api", "targetType": "openApiSchema", "schemaSource": {"inline": {"path": "claims-openapi.json"}},
    "outboundAuth": {"type": "API_KEY", "credentialName": "claims-api-key", "location": "HEADER", "parameterName": "X-API-Key"}}, indent=1))
print("Two tools for the gateway:", ", ".join(NAMES.values()))
