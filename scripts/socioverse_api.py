#!/usr/bin/env python3
"""
Socioverse API helper - make authenticated requests to the Socioverse REST API.

Usage:
    python3 socioverse_api.py --method GET --path /v1/health
    python3 socioverse_api.py --method POST --path /v1/posts/schedule --data '{"caption":"..."}'
    python3 socioverse_api.py --method GET --path /v1/leads --output leads.json
"""

import os
import sys
import json
import argparse
import logging
from pathlib import Path

try:
    import requests
except ImportError:
    print("Error: requests not installed. Run: pip install requests")
    sys.exit(1)

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent.parent.parent.parent.parent / ".env")
except ImportError:
    pass

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

BASE_URL = "https://api.socioverse.io"


def make_request(method: str, path: str, data: dict = None, params: dict = None, api_key: str = None) -> dict:
    api_key = api_key or os.getenv("SOCIOVERSE_API_KEY")
    if not api_key:
        logger.error("Error: SOCIOVERSE_API_KEY not set in .env")
        sys.exit(1)

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    url = f"{BASE_URL}{path}"
    response = requests.request(
        method=method.upper(),
        url=url,
        headers=headers,
        json=data,
        params=params,
    )

    if not response.ok:
        logger.error(f"API Error {response.status_code}: {response.text}")
        sys.exit(1)

    return response.json()


def main():
    parser = argparse.ArgumentParser(description="Socioverse API helper")
    parser.add_argument("--method", required=True, choices=["GET", "POST", "PATCH", "DELETE", "PUT"])
    parser.add_argument("--path", required=True, help="API path, e.g. /v1/health")
    parser.add_argument("--data", default=None, help="JSON body as string")
    parser.add_argument("--params", default=None, help="Query params as JSON string")
    parser.add_argument("--output", default=None, help="Save response to file")
    parser.add_argument("--dry-run", action="store_true", help="Print request without executing")
    args = parser.parse_args()

    data = json.loads(args.data) if args.data else None
    params = json.loads(args.params) if args.params else None

    if args.dry_run:
        logger.info(f"DRY RUN: {args.method} {BASE_URL}{args.path}")
        if data:
            logger.info(f"Body: {json.dumps(data, indent=2)}")
        if params:
            logger.info(f"Params: {json.dumps(params, indent=2)}")
        return

    result = make_request(args.method, args.path, data=data, params=params)

    if args.output:
        with open(args.output, "w") as f:
            json.dump(result, f, indent=2)
        logger.info(f"Saved to {args.output}")
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
