# Start here — Jake's final project

The application and pipeline files are prepared. You do not need to edit an IP
address or put any passwords in the code.

## 1. Put this new project on GitHub

The download contains a project folder named **225-final-project**. Extract the ZIP
before opening it. In VS Code, choose **File → Open Folder** and open that exact
folder, the one containing `app.py`, `Jenkinsfile`, and this document.

The supplied project includes its own initialized Git history, so VS Code should
recognize this folder as a separate repository. Its initial commit contains all
the application files. Do not copy them into an old lab repository.

In VS Code's **Source Control**, choose **Publish to GitHub** (or **Publish Branch**).
Choose your **JLuzzy** account and publish a **public repository** named
**225-final-project**. Public lets Jenkins check it out without adding a GitHub credential.
If VS Code asks you to sign in, use your existing GitHub account.

After publishing, verify that `Jenkinsfile` appears at the root of your new GitHub
repository. The expected URL is:

`https://github.com/JLuzzy/225-final-project`

### If you prefer the terminal

Create a blank public repository named `225-final-project` on GitHub first. Do not
add a README, license, or `.gitignore` on GitHub, since the project already has its
own initial commit. Then, in the terminal opened **inside this project folder**, run:

```powershell
git rev-parse --show-toplevel
git status
git remote add origin https://github.com/JLuzzy/225-final-project.git
git push -u origin main
```

The first command must print the **225-final-project** folder, not `C:\Users\jakel`.
If `origin` already exists because you published through VS Code, skip adding it again.

## 2. Create a NEW Jenkins pipeline

This final assignment requires a new pipeline. Keep your previous lab job.

1. Connect to the school VPN and open Jenkins.
2. Select **New Item**.
3. Name it **lusnakj-final-project**.
4. Select **Pipeline**, then **OK**.
5. Under Pipeline, choose **Pipeline script from SCM**.
6. SCM: **Git**.
7. Repository URL: **https://github.com/JLuzzy/225-final-project.git**.
8. Git credentials: leave empty for the public repository.
9. Branch Specifier: ***/main**.
10. Script Path: **Jenkinsfile**.
11. Save and select **Build Now**.

No new Docker Hub account or Kubernetes cluster is required. The Jenkinsfile uses
the existing `roseaw-dockerhub` Docker credential and `lusnakj-225` Kubernetes
Secret file credential. Both must still be valid.

## 3. Open the deployed app

When the build succeeds, open **Console Output** and search for:

**OPEN YOUR FINAL PROJECT:**

Copy the complete `http://NODE-IP:NODE-PORT` URL, including the port number. You
can also find it in the build artifact **reports/deployment-url.txt**.

Stay connected to the school VPN. This project uses a separate NodePort service,
so you should not reuse the old LoadBalancer address `10.48.229.28` for this app.

## 4. Demonstrate it for the rubric

- Show the new GitHub repository and Jenkins job.
- Briefly explain the important Jenkinsfile stages.
- Show the Ruff/Bandit static analysis stage and passing automated tests.
- Show the application Docker build, rollout, and live verification.
- Open the page and calculate `10.20.30.45/27`.
- Show its network `10.20.30.32/27`, 30 usable addresses, and range `.33` through `.62`.
- Try `192.0.2.10/31`, then an invalid address.
- Show the build ID in the footer and explain the value of the pipeline.

## If a build fails

| Where it fails | What to check |
| --- | --- |
| Checkout | Confirm the repo is public, contains the files, and uses branch `main` |
| Docker commands | Use the same Jenkins installation/agent as the working labs; it needs Docker access |
| Ruff/Bandit/tests | Open that stage's output and archived reports; fix the error and commit the change |
| Docker push | Confirm the credential ID is `roseaw-dockerhub` and it still has access to `cithit/lusnakj` |
| Credential missing | In Jenkins, confirm `lusnakj-225` exists as a **Secret file** credential accessible to this job |
| Kubernetes says `system:unauthenticated` / Forbidden | Refresh the existing kubeconfig credential from Rancher, as in the previous lab |
| Rollout timeout | In Rancher, inspect pods labeled `app.kubernetes.io/name=subnet-scout`, especially Recent Events |
| Verification Job fails | The stage prints the Job logs. It checks the correct build, page, calculation API, and invalid input |
| Browser times out after success | Confirm VPN, node IP, and the complete printed NodePort URL. School networking must permit that NodePort |

If Docker Hub is private, the cluster will also need a pull credential. The prepared
setup follows the public class image repository already used by the earlier labs.

The first build downloads dependencies and image layers, so it may take longer.
Test failures stop deployment. A green build requires rollout completion and an
HTTP check against the running application, rather than only accepting the YAML.
