# Retrospective recording guide

Use this as a guide while showing your actual results. Do not say a build or
deployment succeeded until it has succeeded on your Jenkins and cluster.

## A simple recording order

1. **Introduce the application.**
   “For my final project, I built Subnet Scout, an IPv4 subnet calculator. You enter
   an address and a prefix, and it shows the network and usable address range.
   I chose it because it connects with the networking work I’m studying.”

2. **Show the code and explain the pipeline.**
   “The application and the Jenkinsfile are in the same repository. Jenkins gets
   that code, checks it, and runs the tests before it builds the application image.
   That means a failed check can stop a problem from reaching the deployment.”

3. **Show static code testing.**
   Point to the Ruff and Bandit commands and their console results.
   “Ruff checks the Python code for problems such as undefined names and unused
   imports. Bandit looks for common security issues. These checks inspect the code
   without needing to click through the website.”

4. **Show automated tests.**
   Point to a normal subnet test, a /31 or /32 edge case, and an invalid-input test.
   “The tests check actual results, including small subnets and incorrect input.
   Coverage helps me see which application code the tests exercise, although a
   high percentage by itself does not prove there are no bugs.”

5. **Show the Docker build and deployment.**
   “Docker packages the application and its dependencies. The image tag contains
   the Jenkins build number and part of the Git commit, so I can connect the
   running application to the code that produced it. Jenkins deploys that same
   tested image and waits for Kubernetes to report it ready.”

6. **Show the live website.**
   Use `10.20.30.45/27`, `/31`, and invalid input. Show the footer build ID.
   Explain that the final verification also sends HTTP requests to the deployed
   service and checks its calculation and build version.

7. **Explain the value and what you learned.**
   “The main value is having a repeatable process. I can make a change without
   repeating every build and deployment step by hand. The checks give me feedback
   early, and the build number helps me see what is running. For a larger project,
   I would add monitoring and choose additional tests based on the risks.”

8. **Acknowledge AI assistance.**
   “I used AI to help create and organize the initial code, tests, and pipeline.
   I reviewed the files and used the actual build and application results to
   understand and demonstrate the process. The references are in SOURCES.md.”

Only say the last statements about your review after you have actually reviewed
and understood the files. Mention any real failure you encountered, how you
identified it, and what you changed. That is useful retrospective material.

## Optional small change to demonstrate CI

Change the subtitle in `templates/index.html`, commit, and push. Wait for polling
(up to five minutes after a successful initial build), or choose Build Now.
Show the updated page and a new build ID. Leave the required input/result text
alone unless you also update the checks that intentionally depend on that text.
