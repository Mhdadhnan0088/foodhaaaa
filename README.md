# Foodie – Online Food Delivery (Django + Docker + Jenkins + AWS EC2)

## Run locally (SQLite, no Docker)
    python -m venv venv && source venv/bin/activate
    pip install Django==4.2.* Pillow        # mysqlclient only needed for MySQL
    python manage.py migrate
    python manage.py seed_demo
    python manage.py createsuperuser
    python manage.py runserver

## Run with Docker (MySQL + Gunicorn + Nginx)
    cp .env.example .env     # edit values
    docker compose up -d --build
    docker compose exec web python manage.py seed_demo
    docker compose exec web python manage.py createsuperuser
Open http://localhost (admin at /admin/, health check at /health/).

## Deploy on AWS EC2 (Ubuntu)
1. Launch EC2, open ports 22 and 80 in the security group.
2. Install Docker: `curl -fsSL https://get.docker.com | sh && sudo usermod -aG docker ubuntu`
3. `git clone <your-repo> ~/foodie && cd ~/foodie && cp .env.example .env` and edit it
   (set ALLOWED_HOSTS / CSRF_TRUSTED_ORIGINS to the EC2 IP or domain).
4. `docker compose up -d --build`

## Jenkins CI/CD
- Jenkins needs Docker installed and the `jenkins` user in the `docker` group.
- Credentials: `dockerhub-creds` (username/password), `ec2-ssh-key` (SSH private key).
- Edit `IMAGE` and `EC2_HOST` in the `Jenkinsfile`, create a Pipeline job from your GitHub repo,
  and add a GitHub webhook for auto-builds.
- Pipeline: Checkout -> Build -> Test -> Push to Docker Hub -> SSH deploy to EC2.
