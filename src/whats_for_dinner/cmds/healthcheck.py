#!/usr/bin/env python3
"""Simple healthcheck script for the backend service."""

import os
import sys
import urllib.error
import urllib.request


def main():
    """Check if the backend service is healthy by querying the health endpoint."""
    host = os.getenv("UVICORN_HOST", "localhost")
    port = os.getenv("UVICORN_PORT", "8000")
    try:
        response = urllib.request.urlopen(f"http://{host}:{port}/api/v1/health")
        if response.getcode() == 200:
            sys.exit(0)
    except (urllib.error.URLError, urllib.error.HTTPError):
        pass

    sys.exit(1)


if __name__ == "__main__":
    main()
