# References and AI assistance

Official sources used when preparing this project, accessed December 7, 2026:

- Python Software Foundation. **ipaddress — IPv4/IPv6 manipulation library.**
  https://docs.python.org/3/library/ipaddress.html
  Used for network calculations and the /31 and /32 host-range behavior.
- Pallets. **Flask documentation** and **Deploying with Gunicorn.**
  https://flask.palletsprojects.com/en/stable/
  https://flask.palletsprojects.com/en/stable/deploying/gunicorn/
- Jenkins. **Using a Jenkinsfile.**
  https://www.jenkins.io/doc/book/pipeline/jenkinsfile/
- Kubernetes. **Service.**
  https://kubernetes.io/docs/concepts/services-networking/service/
  Used for the separate NodePort service.
- Astral. **Ruff.** https://docs.astral.sh/ruff/
- PyCQA. **Bandit.** https://bandit.readthedocs.io/
- pytest contributors. **pytest documentation.** https://docs.pytest.org/
- Python Package Index. Package metadata for Flask, Gunicorn, pytest, pytest-cov,
  Ruff, and Bandit. https://pypi.org/

The existing GitHub lab configuration was checked at:
https://github.com/JLuzzy/225-lab4-1
Only the Docker repository and Jenkins credential identifiers were reused.
Subnet Scout is a new application with its own code, tests, deployment, and pipeline.

**AI assistance:** OpenAI ChatGPT helped generate the application, styles, tests,
Dockerfile, Kubernetes manifests, Jenkinsfile, and documentation. Jacob Lusnak
is responsible for reviewing, configuring, running, and demonstrating the project.
https://chatgpt.com/
