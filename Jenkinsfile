pipeline {
    agent any

    stages {

        stage('Build Docker Image') {
            steps {
                dir('backend') {
                    sh 'docker build -t hospital-management .'
                }
            }
        }

        stage('Stop Old Container') {
            steps {
                sh '''
                docker stop hospital-app || true
                docker rm hospital-app || true
                '''
            }
        }

        stage('Run Container') {
            steps {
                sh '''
                docker run -d \
                  --name hospital-app \
                  -p 5000:5000 \
                  hospital-management
                '''
            }
        }
    }
}
