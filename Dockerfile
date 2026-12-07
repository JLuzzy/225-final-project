FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && groupadd --gid 10001 scout \
    && useradd --uid 10001 --gid scout --create-home scout

# Jenkins uses this stage for static analysis and automated tests.
FROM base AS checks
COPY requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY --chown=scout:scout app.py subnet.py pyproject.toml ./
COPY --chown=scout:scout templates ./templates
COPY --chown=scout:scout static ./static
COPY --chown=scout:scout scripts ./scripts
COPY --chown=scout:scout tests ./tests
USER 10001:10001

# The final image contains the application, without the test tooling.
FROM base AS runtime
ARG BUILD_VERSION=local
ENV BUILD_VERSION=${BUILD_VERSION}
COPY --chown=scout:scout app.py subnet.py ./
COPY --chown=scout:scout templates ./templates
COPY --chown=scout:scout static ./static
COPY --chown=scout:scout scripts/smoke_test.py ./scripts/smoke_test.py
USER 10001:10001
EXPOSE 8080
CMD ["gunicorn", "--no-control-socket", "--bind", "0.0.0.0:8080", "--workers", "2", "--worker-tmp-dir", "/tmp", "--access-logfile", "-", "--error-logfile", "-", "app:app"]
