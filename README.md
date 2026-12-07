# Subnet Scout

A new application for Jacob Lusnak's CIT 225 individual DevOps final project.
Enter an IPv4 address and prefix, such as `10.20.30.45/27`, to calculate its network,
subnet mask, wildcard mask, broadcast address, and usable host range. The page also
shows which bits identify the network. `/31` point-to-point links and `/32` host
routes receive the correct special handling. No database or persistent volume is needed.

**Start with [START_HERE.md](START_HERE.md)** for the GitHub and Jenkins setup.

## How it meets the rubric

| Rubric item | Evidence to show in your video |
| --- | --- |
| Appropriate complexity | A complete web app, reusable calculation logic, JSON API, input validation, separate build stages, tests, deployment health checks, and live verification |
| Docker build | `Build Test Environment` and `Build Application Docker Image` in Jenkins; a multi-stage `Dockerfile` |
| Static code testing | Ruff checks Python code for errors and style issues; Bandit checks for common Python security issues; either can stop the pipeline |
| Deployed project demonstrated | Open the URL printed by Jenkins, calculate a subnet, submit invalid input, and show the build identifier at the bottom |

## Pipeline

1. **Checkout**: retrieve the repository and derive a unique image tag from the build number and commit.
2. **Build Test Environment**: build a container with the pinned test tools.
3. **Static Code Analysis**: run Ruff and Bandit before publishing anything.
4. **Automated Tests**: run pytest and require at least 90% coverage of the application/calculation modules.
5. **Build Application Docker Image**: build a smaller runtime image served by Gunicorn.
6. **Test Application Container**: check the real HTTP page, health endpoint, calculation API, and validation behavior inside that image.
7. **Push Docker Image**: publish the tested image with the existing class Docker Hub credential.
8. **Deploy to Kubernetes**: apply the manifest with that exact image and wait for the rollout.
9. **Verify Deployed Application**: run an HTTP test from a temporary Kubernetes Job and print the browser URL.

The application runs as a non-root user. Its Kubernetes container has a read-only
root filesystem, a small temporary directory, and resource limits. The deployment
uses its own names and labels and does not modify the previous Flask lab.

Jenkins archives the security report, test results, coverage report, rendered
manifests, and `deployment-url.txt`. It polls GitHub every five minutes after the
first build and only builds when it finds changes. Required checks return nonzero
on failure, so later build/deployment stages stop.

## Existing class configuration

| Setting | Prepared value |
| --- | --- |
| Suggested GitHub repository | `https://github.com/JLuzzy/225-final-project.git` |
| New Jenkins job | `lusnakj-final-project` |
| Docker repository | `cithit/lusnakj` |
| Docker credential ID | `roseaw-dockerhub` |
| Kubernetes Secret file credential ID | `lusnakj-225` |
| Kubernetes namespace | `default` |
| Application deployment/service | `subnet-scout` |
| Container port | `8080` |
| External access | NodePort chosen automatically by Kubernetes; full URL printed by Jenkins |

Credential **IDs are names**, not passwords. The real credentials remain in Jenkins.
The IDs above match the working Lab 4.1 repository. Their current validity and the
school cluster's availability must be checked by the actual Jenkins build.

The image tag starts with `scout-`, so it does not reuse the older labs' `build-*`
tags. This project uses a new application deployment and a new Jenkins job.

## Local development (optional)

Python 3.12 is the reference runtime. On Windows, use these commands from this project folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m flask --app app run --port 8080
```

Open `http://127.0.0.1:8080`. Jenkins uses Gunicorn in Linux containers instead of
the Flask development server. You do not need to install Python on your PC to
build this project through the prepared Jenkins pipeline.

Run the checks locally:

```powershell
.\.venv\Scripts\ruff.exe check app.py subnet.py scripts tests
.\.venv\Scripts\bandit.exe -r app.py subnet.py scripts
.\.venv\Scripts\pytest.exe --cov=app --cov=subnet --cov-report=term-missing
```

The requirements files pin the resolved package versions. `requirements-dev.in`
records the direct development dependencies used to produce the development lock file.

## Endpoints

| Endpoint | Behavior |
| --- | --- |
| `GET /` | Calculator page with an initial example |
| `POST /` | Calculate the submitted `cidr` form value |
| `POST /api/calculate` | Accept JSON such as `{"cidr":"10.20.30.45/27"}` |
| `GET /healthz` | Return the service name, health status, and build identifier |

Invalid calculation input returns HTTP 400. Requests exceeding 4 KB return HTTP 413.
The conventional usable-host count does not override special-use address reservations.

## Files worth explaining in the retrospective

- `subnet.py`: subnet calculation rules and edge cases.
- `app.py`: the web page, API, validation responses, and build identity.
- `tests/`: calculation cases and HTTP/form behavior.
- `Dockerfile`: test stage and application stage.
- `Jenkinsfile`: the source-controlled build/test/deploy process.
- `deployment.yaml`: the deployment, health probes, resources, and NodePort service.
- `k8s/verify-job.yaml`: checks the application after deployment.
- `scripts/smoke_test.py`: checks HTTP behavior and confirms the correct build.

See [RETROSPECTIVE.md](RETROSPECTIVE.md) for a recording checklist and natural talking points.
References and AI assistance are listed in [SOURCES.md](SOURCES.md).
