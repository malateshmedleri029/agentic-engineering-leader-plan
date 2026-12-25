#!/usr/bin/env bash
set -euo pipefail
uv sync
uv run python scripts/make_token.py ana claims.read > /dev/null
{
  echo "HUB_PUBLIC_KEY=/app/keys/public.pem"
} > .hub.env
docker compose up -d --build
sleep 3
docker compose exec -T --index 1 hub uv run --no-sync python -m fde_lab.hub_db
echo "Hub: http://localhost:8080/mcp"
echo "Token: uv run python scripts/make_token.py ana claims.read claims.write"
