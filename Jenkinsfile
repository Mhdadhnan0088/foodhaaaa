pipeline {
    agent any

    environment {
IMAGE    = 'your-real-dockerhub-username/foodie'
EC2_HOST = 'your-real-ec2-public-ip'
        TAG     = "${env.BUILD_NUMBER}"
     
        EC2_USER = 'ubuntu'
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

        stage('Deploy to EC2') {
            steps {
                sshagent(['ec2-ssh-key']) {
                    sh '''
                        ssh -o StrictHostKeyChecking=no $EC2_USER@$EC2_HOST "
                          cd ~/foodie &&
                          git pull origin main &&
                          export APP_IMAGE=$IMAGE:$TAG &&
                          docker compose pull web &&
                          docker compose up -d &&
                          docker image prune -f
                        "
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
