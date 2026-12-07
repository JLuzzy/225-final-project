pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 25, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    // After the first build, Jenkins checks GitHub for changes every five minutes.
    // It only starts another build when a new commit exists.
    triggers {
        pollSCM('H/5 * * * *')
    }

    environment {
        // Existing Jenkins credential IDs. Keep credential values out of source control.
        DOCKER_CREDENTIALS_ID = 'roseaw-dockerhub'
        DOCKER_IMAGE = 'cithit/lusnakj'
        KUBE_CREDENTIALS_ID = 'lusnakj-225'
        KUBE_NAMESPACE = 'default'
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                // Uses the repository entered in this NEW Jenkins job.
                checkout scm
                script {
                    env.SHORT_SHA = sh(script: 'git rev-parse --short=8 HEAD', returnStdout: true).trim()
                    env.IMAGE_TAG = "scout-${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                    env.DEPLOY_IMAGE = "${env.DOCKER_IMAGE}:${env.IMAGE_TAG}"
                    env.CHECK_IMAGE = "${env.DOCKER_IMAGE}:scout-checks-${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                    env.VERIFY_JOB = "subnet-scout-verify-${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                }
                sh '''
                    mkdir -p reports
                    command -v docker
                    command -v kubectl
                    docker info > /dev/null
                '''
            }
        }

        stage('Build Test Environment') {
            steps {
                // Test tooling runs in Docker; Jenkins does not need Python installed.
                sh 'docker build --target checks -t "$CHECK_IMAGE" .'
            }
        }

        stage('Static Code Analysis') {
            steps {
                sh '''
                    docker run --rm --user "$(id -u):$(id -g)" \
                      -e HOME=/tmp \
                      "$CHECK_IMAGE" \
                      ruff check --no-cache app.py subnet.py scripts tests
                '''
                sh '''
                    docker run --rm --user "$(id -u):$(id -g)" \
                      -e HOME=/tmp -v "$WORKSPACE/reports:/reports" \
                      "$CHECK_IMAGE" \
                      bandit -r app.py subnet.py scripts -f json -o /reports/bandit.json
                '''
            }
        }

        stage('Automated Tests') {
            steps {
                sh '''
                    docker run --rm --user "$(id -u):$(id -g)" \
                      -e HOME=/tmp -e COVERAGE_FILE=/tmp/.coverage \
                      -v "$WORKSPACE/reports:/reports" \
                      "$CHECK_IMAGE" \
                      pytest -p no:cacheprovider \
                      --junitxml=/reports/tests.xml \
                      --cov=app --cov=subnet \
                      --cov-report=term-missing \
                      --cov-report=xml:/reports/coverage.xml --cov-fail-under=90
                '''
            }
        }

        stage('Build Application Docker Image') {
            steps {
                sh '''
                    docker build --target runtime \
                      --build-arg BUILD_VERSION="$IMAGE_TAG" \
                      -t "$DEPLOY_IMAGE" .
                '''
            }
        }

        stage('Test Application Container') {
            steps {
                sh '''
                    CONTAINER="subnet-scout-check-${BUILD_NUMBER}-${SHORT_SHA}"
                    trap 'docker rm -f "$CONTAINER" > /dev/null 2>&1 || true' EXIT
                    docker run -d --name "$CONTAINER" "$DEPLOY_IMAGE"
                    if ! docker exec "$CONTAINER" python scripts/smoke_test.py \
                        http://127.0.0.1:8080 --expected-version "$IMAGE_TAG"; then
                        docker logs "$CONTAINER"
                        exit 1
                    fi
                '''
            }
        }

        stage('Push Docker Image') {
            steps {
                script {
                    docker.withRegistry('https://index.docker.io/v1/', env.DOCKER_CREDENTIALS_ID) {
                        docker.image(env.DEPLOY_IMAGE).push()
                    }
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                withCredentials([file(credentialsId: env.KUBE_CREDENTIALS_ID, variable: 'KUBECONFIG')]) {
                    sh '''
                        sed -e "s|__IMAGE__|$DEPLOY_IMAGE|g" \
                            -e "s|__BUILD_VERSION__|$IMAGE_TAG|g" \
                            deployment.yaml > reports/deployment-rendered.yaml
                        kubectl -n "$KUBE_NAMESPACE" apply -f reports/deployment-rendered.yaml
                        kubectl -n "$KUBE_NAMESPACE" rollout status deployment/subnet-scout --timeout=180s
                    '''
                }
            }
        }

        stage('Verify Deployed Application') {
            steps {
                withCredentials([file(credentialsId: env.KUBE_CREDENTIALS_ID, variable: 'KUBECONFIG')]) {
                    sh '''
                        sed -e "s|__IMAGE__|$DEPLOY_IMAGE|g" \
                            -e "s|__BUILD_VERSION__|$IMAGE_TAG|g" \
                            -e "s|__VERIFY_JOB__|$VERIFY_JOB|g" \
                            k8s/verify-job.yaml > reports/verify-job-rendered.yaml
                        kubectl -n "$KUBE_NAMESPACE" apply -f reports/verify-job-rendered.yaml
                    '''
                    script {
                        try {
                            sh 'kubectl -n "$KUBE_NAMESPACE" wait --for=condition=complete --timeout=120s job/"$VERIFY_JOB"'
                        } finally {
                            sh(script: 'kubectl -n "$KUBE_NAMESPACE" logs job/"$VERIFY_JOB"', returnStatus: true)
                            sh(script: 'kubectl -n "$KUBE_NAMESPACE" delete job "$VERIFY_JOB" --ignore-not-found=true', returnStatus: true)
                        }
                    }
                    sh '''
                        kubectl -n "$KUBE_NAMESPACE" get pods,service -l app.kubernetes.io/name=subnet-scout -o wide
                        NODE_PORT="$(kubectl -n "$KUBE_NAMESPACE" get service subnet-scout -o jsonpath='{.spec.ports[0].nodePort}')"
                        NODE_IP="$(kubectl get nodes -o jsonpath='{.items[0].status.addresses[?(@.type=="InternalIP")].address}')"
                        printf '\\nOPEN YOUR FINAL PROJECT: http://%s:%s\\n\\n' "$NODE_IP" "$NODE_PORT"
                        printf 'http://%s:%s\\n' "$NODE_IP" "$NODE_PORT" > reports/deployment-url.txt
                    '''
                }
            }
        }
    }

    post {
        always {
            // Standard artifact archiving avoids requiring extra reporting plugins.
            archiveArtifacts artifacts: 'reports/**/*', allowEmptyArchive: true
        }
        success {
            echo 'Subnet Scout passed static analysis, automated tests, container checks, rollout, and live HTTP verification.'
            echo 'Open reports/deployment-url.txt in the build artifacts for your website URL.'
        }
        failure {
            echo 'A required check failed. Later stages stopped. Open the failed stage and build artifacts for details.'
        }
        cleanup {
            // Only removes this build's local test image, never shared Docker caches.
            sh(script: 'if [ -n "$CHECK_IMAGE" ]; then docker image rm "$CHECK_IMAGE" > /dev/null 2>&1 || true; fi', returnStatus: true)
        }
    }
}
