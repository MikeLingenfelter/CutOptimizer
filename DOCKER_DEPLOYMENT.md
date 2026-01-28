# Docker Deployment Guide
## Wood & Steel Workshoppe - Cut Optimizer

Complete guide for deploying the Cut Optimizer using Docker and Docker Compose.

---

## 📋 Prerequisites

- **Docker** 20.10+ installed
- **Docker Compose** 2.0+ installed
- 2GB RAM minimum
- 10GB disk space minimum

### Installing Docker

#### Ubuntu/Debian
```bash
# Update package index
sudo apt-get update

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo apt-get install docker-compose-plugin

# Add user to docker group (optional, to run without sudo)
sudo usermod -aG docker $USER
newgrp docker

# Verify installation
docker --version
docker compose version
```

#### CentOS/RHEL
```bash
# Install Docker
sudo yum install -y yum-utils
sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo yum install docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Start Docker
sudo systemctl start docker
sudo systemctl enable docker

# Verify installation
docker --version
docker compose version
```

#### macOS
```bash
# Download and install Docker Desktop from:
# https://www.docker.com/products/docker-desktop

# Verify installation
docker --version
docker compose version
```

#### Windows
Download and install Docker Desktop from:
https://www.docker.com/products/docker-desktop

---

## 🚀 Quick Start

### 1. Download Application Files

Ensure you have these files in your directory:
```
cut-optimizer/
├── Dockerfile
├── docker-compose.yml
├── app.py
├── index.html
├── requirements.txt
├── nginx.conf
└── .env.example
```

### 2. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Generate a secure secret key
python3 -c "import secrets; print(secrets.token_hex(32))"

# Edit .env file and update SECRET_KEY
nano .env
```

### 3. Build and Start

```bash
# Build and start the application
docker compose up -d

# View logs
docker compose logs -f

# Check status
docker compose ps
```

### 4. Access Application

Open your browser and navigate to:
```
http://localhost:5000
```

Default credentials:
- Username: `admin`
- Password: `admin123`

**Important**: Change the admin password immediately!

---

## 🏗️ Deployment Options

### Option 1: Direct Container (Simplest)

Run without Docker Compose:

```bash
# Build the image
docker build -t cut-optimizer:latest .

# Run the container
docker run -d \
  --name cut-optimizer \
  -p 5000:5000 \
  -v cut-optimizer-data:/app/data \
  -e SECRET_KEY=your-secret-key-here \
  --restart unless-stopped \
  cut-optimizer:latest

# View logs
docker logs -f cut-optimizer

# Stop container
docker stop cut-optimizer

# Start container
docker start cut-optimizer

# Remove container
docker rm -f cut-optimizer
```

### Option 2: Docker Compose (Recommended)

Using the provided `docker-compose.yml`:

```bash
# Start services
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down

# Stop and remove volumes (WARNING: deletes data)
docker compose down -v

# Restart services
docker compose restart

# Rebuild after code changes
docker compose up -d --build
```

### Option 3: Docker Compose with Nginx

For production with reverse proxy:

```bash
# Start with Nginx profile
docker compose --profile with-nginx up -d

# This starts both cut-optimizer and nginx containers
# Access via http://localhost (port 80)
```

---

## 🔧 Configuration

### Environment Variables

Edit `.env` file:

```env
# Required: Change this!
SECRET_KEY=your-generated-secret-key-here

# Optional
FLASK_ENV=production
DATABASE_PATH=/app/data/cut_optimizer.db
GUNICORN_WORKERS=4
GUNICORN_TIMEOUT=120
```

### Docker Compose Customization

Edit `docker-compose.yml` to customize:

#### Change Port Mapping
```yaml
ports:
  - "8080:5000"  # Access on port 8080 instead of 5000
```

#### Add Resource Limits
```yaml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 2G
    reservations:
      memory: 512M
```

#### Add Logging Configuration
```yaml
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

---

## 📊 Data Persistence

### Database Volume

Data is automatically persisted in a Docker volume:

```bash
# View volumes
docker volume ls

# Inspect volume
docker volume inspect cut-optimizer_cut-optimizer-data

# Backup database
docker run --rm -v cut-optimizer_cut-optimizer-data:/data -v $(pwd):/backup \
  alpine tar czf /backup/backup-$(date +%Y%m%d-%H%M%S).tar.gz -C /data .

# Restore database
docker run --rm -v cut-optimizer_cut-optimizer-data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/backup-YYYYMMDD-HHMMSS.tar.gz -C /data
```

### Using Host Directory

To use a local directory instead of Docker volume:

```yaml
volumes:
  # Replace this line in docker-compose.yml
  - ./data:/app/data  # Use local ./data directory
```

---

## 🔒 Security Best Practices

### 1. Change Default Credentials

After first login:
1. Login as admin
2. Create new admin user with strong password
3. Delete or disable default admin

### 2. Secure Secret Key

```bash
# Generate strong secret key
python3 -c "import secrets; print(secrets.token_hex(32))"

# Add to .env file
echo "SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')" >> .env
```

### 3. Run as Non-Root

The Dockerfile already creates and uses a non-root user (`appuser`).

### 4. Network Security

Use Nginx reverse proxy with SSL:

```yaml
# docker-compose.yml with SSL
nginx:
  volumes:
    - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
    - ./ssl:/etc/nginx/ssl:ro  # Your SSL certificates
    - ./nginx-ssl.conf:/etc/nginx/conf.d/ssl.conf:ro
```

### 5. Firewall Configuration

```bash
# Ubuntu/Debian with UFW
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# CentOS/RHEL with firewalld
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

---

## 🔍 Monitoring and Logs

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f cut-optimizer

# Last 100 lines
docker compose logs --tail=100 cut-optimizer

# Since specific time
docker compose logs --since 2024-01-01T00:00:00
```

### Container Stats

```bash
# Real-time stats
docker stats cut-optimizer

# One-time stats
docker stats --no-stream cut-optimizer
```

### Health Checks

```bash
# Check container health
docker inspect --format='{{.State.Health.Status}}' cut-optimizer

# Manual health check
curl http://localhost:5000/api/health
```

### Application Logs Inside Container

```bash
# Access container shell
docker exec -it cut-optimizer /bin/bash

# View application logs (if configured)
docker exec cut-optimizer cat /app/logs/app.log
```

---

## 🔄 Updates and Maintenance

### Update Application

```bash
# Stop services
docker compose down

# Pull latest code (if using git)
git pull

# Rebuild and start
docker compose up -d --build

# Verify
docker compose ps
```

### Database Backup Schedule

Create backup script (`backup.sh`):

```bash
#!/bin/bash
BACKUP_DIR="./backups"
DATE=$(date +%Y%m%d-%H%M%S)

mkdir -p $BACKUP_DIR

docker run --rm \
  -v cut-optimizer_cut-optimizer-data:/data \
  -v $(pwd)/$BACKUP_DIR:/backup \
  alpine tar czf /backup/backup-$DATE.tar.gz -C /data .

# Keep only last 30 days
find $BACKUP_DIR -name "backup-*.tar.gz" -mtime +30 -delete

echo "Backup completed: backup-$DATE.tar.gz"
```

```bash
# Make executable
chmod +x backup.sh

# Add to crontab (daily at 2 AM)
crontab -e
# Add: 0 2 * * * /path/to/backup.sh
```

### Clean Up

```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove unused volumes (BE CAREFUL!)
docker volume prune

# Remove everything unused
docker system prune -a
```

---

## 🌐 Production Deployment

### With Nginx Reverse Proxy and SSL

1. **Obtain SSL Certificate** (Let's Encrypt):

```bash
# Install certbot
sudo apt-get install certbot

# Get certificate (standalone mode)
sudo certbot certonly --standalone -d yourdomain.com

# Certificates will be in: /etc/letsencrypt/live/yourdomain.com/
```

2. **Update docker-compose.yml**:

```yaml
nginx:
  volumes:
    - ./nginx-ssl.conf:/etc/nginx/conf.d/default.conf:ro
    - /etc/letsencrypt:/etc/letsencrypt:ro
```

3. **Create nginx-ssl.conf**:

```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        proxy_pass http://cut-optimizer:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

4. **Start with Nginx**:

```bash
docker compose --profile with-nginx up -d
```

### Using Docker Swarm (Multi-Host)

For high availability:

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml cut-optimizer

# List services
docker stack services cut-optimizer

# Scale service
docker service scale cut-optimizer_cut-optimizer=3

# Remove stack
docker stack rm cut-optimizer
```

### Using Kubernetes (Advanced)

Create Kubernetes manifests:

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cut-optimizer
spec:
  replicas: 2
  selector:
    matchLabels:
      app: cut-optimizer
  template:
    metadata:
      labels:
        app: cut-optimizer
    spec:
      containers:
      - name: cut-optimizer
        image: cut-optimizer:latest
        ports:
        - containerPort: 5000
        env:
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: cut-optimizer-secret
              key: secret-key
        volumeMounts:
        - name: data
          mountPath: /app/data
      volumes:
      - name: data
        persistentVolumeClaim:
          claimName: cut-optimizer-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: cut-optimizer
spec:
  selector:
    app: cut-optimizer
  ports:
  - port: 80
    targetPort: 5000
  type: LoadBalancer
```

---

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker compose logs cut-optimizer

# Common issues:
# 1. Port already in use
sudo lsof -i :5000  # Check what's using port 5000
docker compose down  # Stop services
docker compose up -d

# 2. Permission issues
sudo chown -R $USER:$USER ./data

# 3. Build errors
docker compose build --no-cache
```

### Database Connection Issues

```bash
# Check if volume exists
docker volume ls | grep cut-optimizer

# Check volume contents
docker run --rm -v cut-optimizer_cut-optimizer-data:/data alpine ls -la /data

# Reset database (WARNING: deletes all data)
docker compose down -v
docker compose up -d
```

### Can't Access Application

```bash
# Check if container is running
docker compose ps

# Check container logs
docker compose logs -f

# Check if port is accessible
curl http://localhost:5000/api/health

# Check firewall
sudo ufw status
```

### High Memory Usage

```bash
# Check stats
docker stats cut-optimizer

# Reduce Gunicorn workers in .env
GUNICORN_WORKERS=2

# Add memory limits in docker-compose.yml
deploy:
  resources:
    limits:
      memory: 1G
```

### Slow Performance

```bash
# Increase workers
GUNICORN_WORKERS=8

# Increase timeout
GUNICORN_TIMEOUT=180

# Use better hardware
# Add more CPU/RAM to host
```

---

## 📚 Common Commands Reference

### Docker Commands
```bash
# Build image
docker build -t cut-optimizer:latest .

# Run container
docker run -d -p 5000:5000 --name cut-optimizer cut-optimizer:latest

# Stop container
docker stop cut-optimizer

# Start container
docker start cut-optimizer

# Remove container
docker rm cut-optimizer

# View logs
docker logs -f cut-optimizer

# Execute command in container
docker exec -it cut-optimizer /bin/bash

# Inspect container
docker inspect cut-optimizer
```

### Docker Compose Commands
```bash
# Start services
docker compose up -d

# Stop services
docker compose down

# View logs
docker compose logs -f

# Restart services
docker compose restart

# Rebuild
docker compose build

# Scale service
docker compose up -d --scale cut-optimizer=3

# Execute command
docker compose exec cut-optimizer /bin/bash
```

---

## 🔄 Migration from Non-Docker

If you have an existing installation:

```bash
# 1. Backup existing database
cp cut_optimizer.db cut_optimizer.db.backup

# 2. Copy database to Docker volume
docker run --rm -v cut-optimizer_cut-optimizer-data:/data -v $(pwd):/backup \
  alpine cp /backup/cut_optimizer.db /data/cut_optimizer.db

# 3. Start Docker services
docker compose up -d
```

---

## 💡 Tips and Best Practices

1. **Always use .env for secrets** - Never commit secrets to git
2. **Regular backups** - Automate database backups
3. **Monitor logs** - Set up log monitoring/alerting
4. **Update regularly** - Keep Docker and images updated
5. **Use volumes** - For persistent data
6. **Health checks** - Monitor application health
7. **Resource limits** - Prevent container from consuming all resources
8. **Network isolation** - Use Docker networks for security
9. **SSL/TLS** - Always use HTTPS in production
10. **Documentation** - Keep deployment notes

---

## 📞 Support

For Docker-specific issues:
1. Check container logs: `docker compose logs -f`
2. Verify configuration: Review docker-compose.yml and .env
3. Test health endpoint: `curl http://localhost:5000/api/health`
4. Check Docker docs: https://docs.docker.com

---

## 🎓 Additional Resources

- [Docker Documentation](https://docs.docker.com)
- [Docker Compose Documentation](https://docs.docker.com/compose)
- [Best Practices for Writing Dockerfiles](https://docs.docker.com/develop/develop-images/dockerfile_best-practices)
- [Docker Security](https://docs.docker.com/engine/security)

---

**Version 1.0.0** | January 2026 | Docker Deployment
