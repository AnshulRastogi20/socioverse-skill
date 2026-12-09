#!/usr/bin/env python3
"""
Socioverse API helper - authenticated REST calls and MCP read-tool calls.

Usage:
    python3 socioverse_api.py --method GET --path /v1/health
    python3 socioverse_api.py --method GET --path /v1/planets/forms
    python3 socioverse_api.py --method POST --path /v1/planets/bookings \
        --data '{"booking_type_id":"...","start_at":"2026-10-07T10:00:00Z","buyer_email":"a@b.co"}' \
        --idempotency-key book-lead-42
    python3 socioverse_api.py --mcp-tool get_workspace_summary
    python3 socioverse_api.py --mcp-tool list_planet_form_submissions --args '{"form_id":"..."}'

The key comes from SOCIOVERSE_API_KEY, else from the first .env found in the
current directory or any parent, else from a .env next to this skill.

Writes that have an external effect (bookings, refunds, check-in, payouts,
team changes, profile sync) require --idempotency-key. Reuse the same key only
to retry the same request; the API replays the first response.
"""

import os
import sys
import json
import uuid
import argparse
from pathlib import Path

try:
    import requests
except ImportError:
    print("Error: requests not installed. Run: pip install requests", file=sys.stderr)
    sys.exit(1)

BASE_URL = os.getenv("SOCIOVERSE_API_BASE", "https://api.socioverse.io")


def load_env_key() -> str | None:
    key = os.getenv("SOCIOVERSE_API_KEY")
    if key:
        return key
    candidates = [Path.cwd(), *Path.cwd().parents, Path(__file__).resolve().parent.parent]
    for directory in candidates:
        env = directory / ".env"
        if not env.is_file():
            continue
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith("SOCIOVERSE_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def request(method: str, path: str, data=None, params=None, idempotency_key=None) -> dict:
    api_key = load_env_key()
    if not api_key:
        print("Error: SOCIOVERSE_API_KEY is not set (environment or .env).", file=sys.stderr)
        sys.exit(1)
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    response = requests.request(method=method.upper(), url=f"{BASE_URL}{path}", headers=headers,
                                json=data, params=params, timeout=120)
    try:
        body = response.json()
    except ValueError:
        body = {"raw": response.text}
    if not response.ok:
        print(json.dumps({"http_status": response.status_code, **(body if isinstance(body, dict) else {"body": body})}, indent=2),
              file=sys.stderr)
        sys.exit(2)
    if response.headers.get("Idempotent-Replayed") == "true":
        print("(replayed: this Idempotency-Key already ran; this is the original response)", file=sys.stderr)
    return body


def mcp_call(tool: str, args: dict) -> dict:
    """Call one MCP read tool over POST /v1/mcp (JSON-RPC)."""
    payload = {"jsonrpc": "2.0", "id": str(uuid.uuid4()), "method": "tools/call",
               "params": {"name": tool, "arguments": args}}
    result = request("POST", "/v1/mcp", data=payload)
    if "error" in result:
        print(json.dumps(result["error"], indent=2), file=sys.stderr)
        sys.exit(2)
    content = result.get("result", {}).get("content", [])
    text = content[0].get("text") if content else "{}"
    if result.get("result", {}).get("isError"):
        print(text or "tool error", file=sys.stderr)
        sys.exit(2)
    try:
        return json.loads(text)
    except ValueError:
        return {"text": text}


def main():
    parser = argparse.ArgumentParser(description="Socioverse API helper")
    parser.add_argument("--method", choices=["GET", "POST", "PATCH", "DELETE", "PUT"])
    parser.add_argument("--path", help="API path, e.g. /v1/health")
    parser.add_argument("--data", default=None, help="JSON body as string")
    parser.add_argument("--params", default=None, help="Query params as JSON string")
    parser.add_argument("--idempotency-key", default=None, help="Required for external-effect writes")
    parser.add_argument("--mcp-tool", default=None, help="Call an MCP read tool instead of a REST route")
    parser.add_argument("--args", default="{}", help="MCP tool arguments as JSON")
    parser.add_argument("--output", default=None, help="Save response to file")
    parser.add_argument("--dry-run", action="store_true", help="Print the request without executing")
    a = parser.parse_args()

    if a.mcp_tool:
        if a.dry_run:
            print(f"DRY RUN: MCP tools/call {a.mcp_tool} {a.args}")
            return
        result = mcp_call(a.mcp_tool, json.loads(a.args))
    else:
        if not a.method or not a.path:
            parser.error("--method and --path are required (or use --mcp-tool)")
        data = json.loads(a.data) if a.data else None
        params = json.loads(a.params) if a.params else None
        if a.dry_run:
            print(f"DRY RUN: {a.method} {BASE_URL}{a.path}")
            if a.idempotency_key:
                print(f"Idempotency-Key: {a.idempotency_key}")
            if data:
                print(json.dumps(data, indent=2))
            if params:
                print(json.dumps(params, indent=2))
            return
        result = request(a.method, a.path, data=data, params=params, idempotency_key=a.idempotency_key)

    if a.output:
        with open(a.output, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(f"Saved to {a.output}", file=sys.stderr)
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
