pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                echo 'Downloading project from GitHub'
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
               bat '"C:\\Users\\Narasimha Swamy\\AppData\\Local\\Programs\\Python\\Python313\\python.exe" -m pip install -r requirements.txt'
            }
        }

        stage('Run Automated Tests') {
            steps {
              bat '"C:\\Users\\Narasimha Swamy\\AppData\\Local\\Programs\\Python\\Python313\\python.exe" -m pytest -v'
            }
        }

        stage('Build Docker Image') {
            steps {
                bat "C:\\Users\\Narasimha Swamy\\.docker\\cli-plugins\\docker-compose.exe" build
            }
        }

        stage('Deploy Application') {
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

        stage('Install Dependencies') {
            steps {
                bat '"%PYTHON%" -m pip install -r requirements.txt'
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
                powershell -NoProfile -ExecutionPolicy Bypass -Command "$r = Invoke-WebRequest -UseBasicParsing http://localhost:5000/health; if ($r.StatusCode -ne 200) { exit 1 }"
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
                powershell -NoProfile -ExecutionPolicy Bypass -Command "$f = Get-ChildItem backups -Filter *.archive.gz | Sort-Object LastWriteTime -Descending | Select-Object -First 1; if (-not $f) { Write-Error 'Backup not found'; exit 1 }; & $env:PYTHON -m backup.verify $f.FullName; exit $LASTEXITCODE"
                '''
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Application deployed and backup verified!'
        }

        failure {
            echo 'FAILURE: Check the Console Output for errors.'
        }

        always {
            echo 'Jenkins pipeline execution finished.'
        }
    }
}

            steps {
                bat 'do'
            }
        }

        stage('Health Check') {
            steps {
                bat '''
                powershell -NoProfile -Command "$r = Invoke-WebRequest -UseBasicParsing http://localhost:5000/health; if ($r.StatusCode -ne 200) { exit 1 }"
                '''
            }
        }

        stage('Create MongoDB Backup') {
            steps {
                bat 'python -m backup.backup'
            }
        }

        stage('Verify MongoDB Backup') {
            steps {
                bat '''
                powershell -NoProfile -Command "$f = Get-ChildItem backups -Filter *.archive.gz | Sort-Object LastWriteTime -Descending | Select-Object -First 1; if (-not $f) { Write-Error 'Backup not found'; exit 1 }; python -m backup.verify --file $f.FullName; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }"
                '''
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Application deployed and backup verified!'
        }

        failure {
            echo 'FAILURE: Check the Console Output for errors.'
        }

        always {
            echo 'Jenkins pipeline execution finished.'
        }
    }
}
