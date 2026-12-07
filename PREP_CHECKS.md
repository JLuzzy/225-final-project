# Checks performed before delivery

The source package was checked on December 7, 2026.

| Check | Preparation result |
| --- | --- |
| Ruff static analysis | Passed |
| Bandit security analysis | No findings in application and smoke-test code |
| pytest | 42 tests passed |
| Application/calculation coverage | 100% of `app.py` and `subnet.py`, including measured branches |
| Gunicorn startup | Configuration accepted and HTTP smoke test passed |
| Browser behavior | Desktop/mobile page, example buttons, and validation checked |
| Kubernetes YAML | Parsed; service selectors and named ports matched the deployment |
| Jenkinsfile | Groovy syntax parsed; all 15 embedded shell commands passed POSIX shell syntax checks |

These checks do **not** mean the school Jenkins build has already run. This
preparation environment has no Docker daemon and no connection to the school's
Kubernetes cluster. Docker builds, registry permissions, Jenkins-specific pipeline
validation, kubeconfig validity, actual resource availability, and external access
still depend on running the new Jenkins job.

The repository and new Jenkins job must also be created in your account. The
project folder already contains an initial Git commit so you can publish it from
VS Code. Follow `START_HERE.md`; no app configuration edits are expected for the
class setup used in the previous working labs.
