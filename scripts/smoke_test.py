"""Verify a running server over HTTP, including its exact build and calculation."""

import argparse
import http.client
import json
import time
from urllib.parse import urlsplit


def http_request(base_url: str, path: str, payload: dict | None = None):
    parts = urlsplit(base_url)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("Use an http:// or https:// application URL.")
    connection_class = (
        http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
    )
    connection = connection_class(parts.hostname, parts.port, timeout=5)
    try:
        body = json.dumps(payload) if payload is not None else None
        headers = {"Content-Type": "application/json"} if body is not None else {}
        connection.request("POST" if body is not None else "GET", path, body, headers)
        response = connection.getresponse()
        return response.status, response.read().decode("utf-8")
    finally:
        connection.close()


def verify(base_url: str, expected_version: str, attempts: int = 30):
    last_error = "The application did not become ready."
    for _ in range(attempts):
        try:
            status, body = http_request(base_url, "/healthz")
            health = json.loads(body)
            if status == 200 and health == {
                "status": "ok", "service": "subnet-scout", "version": expected_version,
            }:
                break
            last_error = f"Unexpected health response: {status} {body}"
        except (OSError, ValueError, http.client.HTTPException) as exc:
            last_error = str(exc)
        time.sleep(2)
    else:
        raise RuntimeError(last_error)

    status, page = http_request(base_url, "/")
    if status != 200 or "Find your network." not in page:
        raise RuntimeError("The HTML page did not load correctly.")
    status, body = http_request(base_url, "/api/calculate", {"cidr": "10.20.30.45/27"})
    result = json.loads(body)
    if status != 200 or result.get("cidr") != "10.20.30.32/27" or result.get("usable_hosts") != 30:
        raise RuntimeError("The deployed calculation returned an incorrect result.")
    status, _ = http_request(base_url, "/api/calculate", {"cidr": "invalid"})
    if status != 400:
        raise RuntimeError("The deployed server did not reject invalid input.")
    print(f"PASS: {base_url} serves Subnet Scout build {expected_version}.")
    print("PASS: page, subnet calculation, and invalid-input handling.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--expected-version", required=True)
    args = parser.parse_args()
    verify(args.url, args.expected_version)
