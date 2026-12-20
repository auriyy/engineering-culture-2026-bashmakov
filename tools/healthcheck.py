"""Перевірка доступності сервісу через /health."""

import argparse
import sys
from http.client import HTTPConnection, HTTPException, HTTPSConnection
from urllib.parse import urlsplit


def main() -> int:
    parser = argparse.ArgumentParser(description="Перевірка доступності сервісу")
    parser.add_argument("url", help="Базова адреса сервісу без /health")
    args = parser.parse_args()

    try:
        url = urlsplit(args.url)
        if url.scheme not in {"http", "https"} or not url.hostname:
            parser.error("Вкажіть адресу з http:// або https://")

        connection = HTTPSConnection if url.scheme == "https" else HTTPConnection
        client = connection(url.hostname, url.port, timeout=3)

        try:
            client.request("GET", url.path.rstrip("/") + "/health")
            status = client.getresponse().status
        finally:
            client.close()

    except (OSError, HTTPException, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    if status != 200:
        print(f"FAIL: HTTP {status}", file=sys.stderr)
        return 1

    print("OK: HTTP 200")
    return 0


if __name__ == "__main__":
    sys.exit(main())
