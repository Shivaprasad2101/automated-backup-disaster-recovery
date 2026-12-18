pipeline {
    agent any

    environment {
        PYTHON = 'C:\\Users\\Narasimha Swamy\\AppData\\Local\\Programs\\Python\\Python313\\python.exe'
        DOCKER_COMPOSE = 'C:\\Users\\Narasimha Swamy\\.docker\\cli-plugins\\docker-compose.exe'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Downloading project from GitHub'
                checkout scm
            }
        }

        stage('Check Environment') {
            steps {
                bat '"%PYTHON%" --version'
                bat 'docker --version'
                bat 'mongodump --version'
                bat 'mongorestore --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                bat '"%PYTHON%" -m pip install -r requirements.txt'
                bat '"%PYTHON%" -m pip install pytest beautifulsoup4'
            }
        }

        stage('Run Automated Tests') {
            steps {
                bat '"%PYTHON%" -m pytest -v'
            }
        }

        stage('Build Docker Image') {
            steps {
                bat '"%DOCKER_COMPOSE%" build'
            }
        }

        stage('Deploy Application') {
            steps {
                bat '"%DOCKER_COMPOSE%" up -d'
            }
        }

        stage('Health Check') {
            steps {
                bat '''
                powershell -NoProfile -ExecutionPolicy Bypass -Command "$ok = $false; for ($i=1; $i -le 12; $i++) { try { $r = Invoke-WebRequest -UseBasicParsing http://localhost:5000/health -TimeoutSec 5; if ($r.StatusCode -eq 200) { $ok = $true; break } } catch { Start-Sleep -Seconds 5 } }; if (-not $ok) { Write-Error 'Application health check failed'; exit 1 }; Write-Host 'Application is healthy'"
                '''
            }
        }

        stage('Create MongoDB Backup') {
            steps {
                bat '"%PYTHON%" -m backup.backup'
            }
        }

        stage('Verify MongoDB Backup') {
            steps {
                bat '''
                powershell -NoProfile -ExecutionPolicy Bypass -Command "$f = Get-ChildItem backups -Filter *.archive.gz | Sort-Object LastWriteTime -Descending | Select-Object -First 1; if (-not $f) { Write-Error 'Backup not found'; exit 1 }; Write-Host ('Verifying backup: ' + $f.FullName); & $env:PYTHON -m backup.verify $f.FullName; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }"
                '''
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Tests passed, Docker application deployed, and MongoDB backup verified!'
        }

        failure {
            echo 'FAILURE: Check the Jenkins Console Output for errors.'
        }

        always {
            echo 'Jenkins pipeline execution finished.'
        }
    }
}
