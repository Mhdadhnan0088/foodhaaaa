pipeline {
    agent any

    environment {
IMAGE    = 'mhdadhnan/foodie'
        TAG     = "${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Build Image') {
            steps { sh 'docker build -t $IMAGE:$TAG -t $IMAGE:latest .' }
        }

        stage('Test') {
            // No DB_NAME set -> Django uses SQLite, so no MySQL needed in CI
            steps { sh 'docker run --rm --entrypoint "" $IMAGE:$TAG python manage.py test' }
        }

        stage('Push Image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh '''
                        echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                        docker push $IMAGE:$TAG
                        docker push $IMAGE:latest
                    '''
                }
            }
        }

      
    }

    post {
        always  { sh 'docker logout || true' }
        success { echo 'Foodie deployed successfully.' }
        failure { echo 'Pipeline failed - check the logs.' }
    }
}
