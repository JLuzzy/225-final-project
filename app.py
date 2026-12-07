"""Subnet Scout: a stateless Flask application for IPv4 subnet calculations."""

import os

from flask import Flask, jsonify, render_template, request

from subnet import calculate_subnet


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(
        MAX_CONTENT_LENGTH=4096,
        BUILD_VERSION=os.environ.get("BUILD_VERSION", "local"),
    )
    if test_config:
        app.config.update(test_config)

    @app.after_request
    def response_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self'; script-src 'self'; "
            "img-src 'self' data:; form-action 'self'; frame-ancestors 'none'"
        )
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.route("/", methods=["GET", "POST"])
    def index():
        cidr = request.form.get("cidr", "") if request.method == "POST" else "192.168.1.42/24"
        result, error, status = None, None, 200
        try:
            result = calculate_subnet(cidr)
        except ValueError as exc:
            error, status = str(exc), 400
        return render_template(
            "index.html",
            cidr=cidr,
            result=result,
            error=error,
            version=app.config["BUILD_VERSION"],
            is_example=request.method == "GET",
        ), status

    @app.get("/healthz")
    def health():
        return jsonify(status="ok", service="subnet-scout", version=app.config["BUILD_VERSION"])

    @app.post("/api/calculate")
    def calculate_api():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or not isinstance(payload.get("cidr"), str):
            return jsonify(error='Send a JSON object with a "cidr" string.'), 400
        try:
            return jsonify(calculate_subnet(payload["cidr"]))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400

    return app


app = create_app()
