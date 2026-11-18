pipeline {
    agent { label 'midterm-ec2' }
    options { disableConcurrentBuilds(); skipDefaultCheckout(true); timestamps() }
    triggers { githubPush() }
    stages {
        stage('Fetch pushed revision') {
            steps {
                deleteDir()
                checkout scm
                script {
                    env.GIT_COMMIT = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                    env.STUDENT_ID = sh(script: "python3 -c \"import json; print(json.load(open('config.json'))['student_id'])\"", returnStdout: true).trim()
                }
            }
        }
        stage('Train and test') {
            steps {
                sh '''
                    set -eu
                    docker build --target dependencies -t csc418-deps .
                    docker run --rm --user "$(id -u):$(id -g)" -e GIT_COMMIT \
                        -v "$WORKSPACE:/srv" csc418-deps sh -ec 'python train.py && sh ci/test.sh'
                '''
            }
        }
        stage('Package and deploy') {
            steps {
                sh 'docker build -t "csc418-api:$GIT_COMMIT" . && sh ci/deploy.sh'
            }
        }
    }
    post {
        always {
            script {
                withEnv(["BUILD_RESULT=${currentBuild.currentResult}"]) {
                    withCredentials([string(credentialsId: 'midterm-gmail-app-password', variable: 'GMAIL_APP_PASSWORD')]) {
                        sh 'python3 /opt/csc418/notify.py'
                    }
                }
            }
        }
    }
}
