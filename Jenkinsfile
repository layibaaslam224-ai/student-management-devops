pipeline {
    agent any

    environment {
        DOCKER_HOST = 'tcp://docker:2375'
        APP_IMAGE = 'student-app-ci'
        TEST_IMAGE = 'student-tests-ci'
        CI_NETWORK = 'student-ci-network'
        REPORT_VOLUME = 'student-ci-reports'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    docker build -t ${APP_IMAGE} ./app
                    docker run --rm ${APP_IMAGE} npm run lint
                '''
            }
        }

        stage('Build') {
            steps {
                sh '''
                    docker run --rm ${APP_IMAGE} npm run build
                    docker build -t ${TEST_IMAGE} ./tests
                '''
            }
        }

        stage('Start Application and Database') {
            steps {
                sh '''
                    docker network create ${CI_NETWORK}
                    docker volume create ${REPORT_VOLUME}

                    docker run -d \
                      --name student-db-ci \
                      --network ${CI_NETWORK} \
                      -e POSTGRES_USER=student \
                      -e POSTGRES_PASSWORD=student123 \
                      -e POSTGRES_DB=studentdb \
                      --health-cmd="pg_isready -U student -d studentdb" \
                      --health-interval=5s \
                      --health-timeout=5s \
                      --health-retries=20 \
                      postgres:16-alpine

                    for i in $(seq 1 40); do
                        STATUS=$(docker inspect -f '{{.State.Health.Status}}' student-db-ci)
                        if [ "$STATUS" = "healthy" ]; then
                            break
                        fi
                        sleep 3
                    done

                    STATUS=$(docker inspect -f '{{.State.Health.Status}}' student-db-ci)
                    if [ "$STATUS" != "healthy" ]; then
                        docker logs student-db-ci
                        exit 1
                    fi

                    docker run -d \
                      --name student-app-ci \
                      --network ${CI_NETWORK} \
                      -p 3001:3000 \
                      -e DB_USER=student \
                      -e DB_PASSWORD=student123 \
                      -e DB_NAME=studentdb \
                      -e DB_HOST=student-db-ci \
                      -e DB_PORT=5432 \
                      ${APP_IMAGE}

                    docker run -d \
                      --name student-selenium-ci \
                      --network ${CI_NETWORK} \
                      --shm-size=2g \
                      selenium/standalone-chrome:latest
                '''
            }
        }

        stage('Selenium Tests') {
            steps {
                sh '''
                    docker run --rm \
                      --network ${CI_NETWORK} \
                      -e APP_URL=http://student-app-ci:3000 \
                      -e SELENIUM_URL=http://student-selenium-ci:4444/wd/hub \
                      -v ${REPORT_VOLUME}:/reports \
                      ${TEST_IMAGE}
                '''
            }
        }

        stage('Collect Test Report') {
            steps {
                sh '''
                    mkdir -p reports
                    docker run --rm \
                      -v ${REPORT_VOLUME}:/reports \
                      alpine:3.21 \
                      cat /reports/selenium-results.xml \
                      > reports/selenium-results.xml

                    test -s reports/selenium-results.xml
                '''
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/selenium-results.xml'

            sh '''
                docker rm -f student-app-ci student-db-ci student-selenium-ci 2>/dev/null || true
                docker network rm ${CI_NETWORK} 2>/dev/null || true
                docker volume rm ${REPORT_VOLUME} 2>/dev/null || true
            '''
        }
    }
}
