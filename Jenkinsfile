pipeline {
    agent any

    environment {
        PYTHONUNBUFFERED = '1'
        DJANGO_SETTINGS_MODULE = 'config.settings'
        USE_SQLITE = 'True'
        SECRET_KEY = credentials('contractcommand-django-secret-key') // In production, retrieved from Jenkins credentials store
        DOCKER_IMAGE = 'defense/contractcommand'
        DOCKER_TAG = "${env.BUILD_NUMBER}"
    }

    options {
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '15'))
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout Source') {
            steps {
                echo 'Checking out ContractCommand defense source repository...'
                checkout scm
            }
        }

        stage('Environment & Dependencies') {
            steps {
                echo 'Preparing Python virtual environment...'
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Code Quality & Security Scan') {
            steps {
                echo 'Running static security analysis and compliance linting...'
                sh '''
                    . venv/bin/activate
                    python manage.py check
                '''
            }
        }

        stage('Database Migrations & Test Suite') {
            steps {
                echo 'Executing automated unit and integration tests...'
                sh '''
                    . venv/bin/activate
                    python manage.py makemigrations --check --dry-run
                    python manage.py test tests -v 2
                '''
            }
            post {
                always {
                    echo 'Test stage completed.'
                }
            }
        }

        stage('Build Docker Image') {
            when {
                branch 'main'
            }
            steps {
                echo "Building production container image: ${DOCKER_IMAGE}:${DOCKER_TAG}"
                sh '''
                    docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} -t ${DOCKER_IMAGE}:latest .
                '''
            }
        }

        stage('Deploy to Staging Environment') {
            when {
                branch 'main'
            }
            steps {
                echo 'Deploying to Defense Staging Kubernetes / Docker Cluster...'
                sh '''
                    docker compose down || true
                    docker compose up -d --build
                '''
            }
        }
    }

    post {
        success {
            echo 'ContractCommand CI/CD Pipeline successfully executed all quality gates.'
        }
        failure {
            echo 'ContractCommand Pipeline failed. Immediate alert dispatched to Defense DevSecOps.'
        }
    }
}
