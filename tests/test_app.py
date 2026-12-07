"""Exercise the HTML form, JSON API, version endpoint, and error responses."""

import pytest

from app import create_app


@pytest.fixture
def client():
    return create_app({"TESTING": True, "BUILD_VERSION": "test-build"}).test_client()


def test_home_shows_working_example(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"192.168.1.0/24" in response.data
    assert b"IPv4 network calculator" in response.data
    assert b"test-build" in response.data


def test_form_calculates_different_network(client):
    response = client.post("/", data={"cidr": "10.20.30.45/27"})
    assert response.status_code == 200
    assert b"10.20.30.32/27" in response.data
    assert b"10.20.30.62" in response.data


@pytest.mark.parametrize("cidr", ["192.0.2.10/31", "10.0.0.5/32"])
def test_form_renders_small_subnet_exceptions(client, cidr):
    response = client.post("/", data={"cidr": cidr})
    assert response.status_code == 200
    assert b"Not used for" in response.data


def test_invalid_form_has_helpful_error_and_escapes_input(client):
    response = client.post("/", data={"cidr": "<script>alert(1)</script>"})
    assert response.status_code == 400
    assert b'role="alert"' in response.data
    assert b"<script>alert(1)</script>" not in response.data
    assert b"&lt;script&gt;" in response.data


def test_empty_form_does_not_fall_back_to_example(client):
    assert client.post("/", data={}).status_code == 400


def test_health_identifies_app_and_exact_build(client):
    assert client.get("/healthz").json == {
        "status": "ok", "service": "subnet-scout", "version": "test-build",
    }


def test_api_computes_actual_result(client):
    response = client.post("/api/calculate", json={"cidr": "10.20.30.45/27"})
    assert response.status_code == 200
    assert response.json["network_address"] == "10.20.30.32"
    assert response.json["usable_hosts"] == 30


def test_api_reports_bad_address(client):
    response = client.post("/api/calculate", json={"cidr": "wrong/24"})
    assert response.status_code == 400
    assert "error" in response.json


@pytest.mark.parametrize("payload", [{}, [], "text", {"cidr": 24}, {"cidr": None}])
def test_api_requires_correct_json_shape(client, payload):
    assert client.post("/api/calculate", json=payload).status_code == 400


def test_api_rejects_non_json_body(client):
    assert client.post("/api/calculate", data="hello").status_code == 400


def test_request_size_limit(client):
    assert client.post("/api/calculate", json={"cidr": "x" * 5000}).status_code == 413


def test_response_headers_and_local_assets(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    for asset in ["style.css", "app.js", "favicon.svg"]:
        assert client.get(f"/static/{asset}").status_code == 200
