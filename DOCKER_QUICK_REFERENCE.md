# Docker Quick Reference
## Wood & Steel Workshoppe - Cut Optimizer

Quick reference guide for Docker deployment and management.

---

## 📦 Files Required

Ensure these files are in your directory:
```
cut-optimizer/
├── Dockerfile                      # Container definition
├── docker-compose.yml              # SQLite (simple)
├── docker-compose.postgres.yml     # PostgreSQL (production)
├── app.py                          # Application backend
├── index.html                      # Application frontend
├── requirements.txt                # Python dependencies
├── nginx.conf                      # Nginx configuration
├── .env.example                    # Environment template
└── .dockerignore                   # Build optimization
```

---

## 🚀 Quick Start

### 1. Initial Setup
```bash
# Copy environment template
cp .env.example .env

# Generate secret key
python3 -c "import secrets; print(secrets.token_hex(32))"

# Edit .env file with your secret key
nano .env
```

### 2. Start Application
```bash
# Build and start (SQLite)
docker compose up -d

# Or with PostgreSQL
docker compose -f docker-compose.postgres.yml up -d

# View logs
docker compose logs -f
```

### 3. Access
- URL: http://localhost:5000
- Default user: `admin`
- Default pass: `admin123`

---

## 🎯 Common Commands

### Starting & Stopping
```bash
# Start services
docker compose up -d

# Stop services
docker compose down

# Restart services
docker compose restart

# Stop and remove volumes (deletes data!)
docker compose down -v
```

### Viewing Logs
```bash
# All logs (follow)
docker compose logs -f

# Specific service
docker compose logs -f cut-optimizer

# Last 100 lines
docker compose logs --tail=100

# Since specific time
docker compose logs --since 2024-01-01T00:00:00
```

### Updates & Rebuilds
```bash
# Rebuild after code changes
docker compose up -d --build

# Force rebuild
docker compose build --no-cache
docker compose up -d

# Pull latest base images
docker compose pull
docker compose up -d
```

### Status & Health
```bash
# Check status
docker compose ps

# Container stats
docker stats cut-optimizer

# Health check
curl http://localhost:5000/api/health

# Inspect container
docker inspect cut-optimizer
```

---

## 💾 Data Management

### Backup Database
```bash
# SQLite backup
docker run --rm \
  -v cut-optimizer_cut-optimizer-data:/data \
  -v $(pwd)/backups:/backup \
  alpine tar czf /backup/backup-$(date +%Y%m%d-%H%M%S).tar.gz -C /data .

# PostgreSQL backup
docker exec cut-optimizer-postgres \
  pg_dump -U cutoptimizer cut_optimizer > backup-$(date +%Y%m%d-%H%M%S).sql
```

### Restore Database
```bash
# SQLite restore
docker run --rm \
  -v cut-optimizer_cut-optimizer-data:/data \
  -v $(pwd)/backups:/backup \
  alpine tar xzf /backup/backup-YYYYMMDD-HHMMSS.tar.gz -C /data

# PostgreSQL restore
cat backup-YYYYMMDD-HHMMSS.sql | \
  docker exec -i cut-optimizer-postgres \
  psql -U cutoptimizer cut_optimizer
```

### View Database
```bash
# Access SQLite database
docker exec -it cut-optimizer sqlite3 /app/data/cut_optimizer.db

# Access PostgreSQL
docker exec -it cut-optimizer-postgres \
  psql -U cutoptimizer cut_optimizer
```

---

## 🔧 Configuration

### Environment Variables (.env)
```env
# Required
SECRET_KEY=your-generated-secret-key-here

# Optional
FLASK_ENV=production
GUNICORN_WORKERS=4
GUNICORN_TIMEOUT=120

# For PostgreSQL deployment
POSTGRES_PASSWORD=secure-database-password
```

### Change Port
Edit `docker-compose.yml`:
```yaml
ports:
  - "8080:5000"  # Use port 8080 instead
```

### Add Resource Limits
Edit `docker-compose.yml`:
```yaml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 2G
```

### Enable Nginx
```bash
# Start with Nginx profile
docker compose --profile with-nginx up -d

# Access on port 80
curl http://localhost
```

---

## 🔍 Troubleshooting

### Container Won't Start
```bash
# Check logs
docker compose logs

# Check port conflicts
sudo lsof -i :5000
sudo netstat -tulpn | grep 5000

# Restart clean
docker compose down
docker compose up -d
```

### Database Issues
```bash
# Check volume
docker volume ls
docker volume inspect cut-optimizer_cut-optimizer-data

# Reset database (WARNING: deletes data)
docker compose down -v
docker compose up -d
```

### Build Errors
```bash
# Clean build
docker compose build --no-cache
docker compose up -d

# Check disk space
df -h
docker system df
```

### Performance Issues
```bash
# Check resource usage
docker stats

# Increase workers in .env
GUNICORN_WORKERS=8

# Add more resources in docker-compose.yml
```

---

## 🧹 Maintenance

### Clean Up
```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove unused volumes (careful!)
docker volume prune

# Remove all unused
docker system prune -a
```

### Update Application
```bash
# Pull latest code
git pull

# Rebuild and restart
docker compose down
docker compose up -d --build
```

### View Volume Location
```bash
# Find volume path
docker volume inspect cut-optimizer_cut-optimizer-data

# List volume contents
docker run --rm \
  -v cut-optimizer_cut-optimizer-data:/data \
  alpine ls -la /data
```

---

## 📊 Monitoring

### Container Health
```bash
# Health status
docker inspect --format='{{.State.Health.Status}}' cut-optimizer

# Logs monitoring
docker compose logs -f | grep ERROR

# Real-time stats
docker stats --no-stream
```

### Application Health
```bash
# API health check
curl http://localhost:5000/api/health

# Test login endpoint
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

---

## 🌐 Production Deployment

### With SSL Certificate
```bash
# Get Let's Encrypt certificate
sudo certbot certonly --standalone -d yourdomain.com

# Update docker-compose.yml nginx volumes
volumes:
  - /etc/letsencrypt:/etc/letsencrypt:ro

# Use nginx-ssl.conf instead of nginx.conf
```

### High Availability
```bash
# Use PostgreSQL
docker compose -f docker-compose.postgres.yml up -d

# Scale application (requires load balancer)
docker compose up -d --scale cut-optimizer=3
```

### External Database
Edit `.env`:
```env
SQLALCHEMY_DATABASE_URI=postgresql://user:pass@external-host:5432/dbname
```

---

## 🐛 Debug Mode

### Run in Debug Mode
```bash
# Stop production container
docker compose down

# Run debug container
docker run -it --rm \
  -p 5000:5000 \
  -v $(pwd):/app \
  -e FLASK_ENV=development \
  cut-optimizer:latest \
  python app.py
```

### Access Container Shell
```bash
# Get shell in running container
docker exec -it cut-optimizer /bin/bash

# Run commands inside container
docker exec cut-optimizer python -c "print('Hello')"

# Check Python packages
docker exec cut-optimizer pip list
```

---

## 📋 Deployment Checklist

Before going to production:

- [ ] Set secure SECRET_KEY in .env
- [ ] Change default admin password
- [ ] Set up regular backups
- [ ] Configure SSL/TLS
- [ ] Set up monitoring/alerting
- [ ] Configure firewall rules
- [ ] Test backup restoration
- [ ] Document custom configurations
- [ ] Set up log rotation
- [ ] Plan for updates/maintenance

---

## 🆘 Quick Help

### Get Help
```bash
# Docker help
docker --help
docker compose --help

# Container logs
docker compose logs -f

# Health check
curl http://localhost:5000/api/health
```

### Common Issues
1. **Port in use**: Change port in docker-compose.yml
2. **Permission denied**: Check Docker group membership
3. **Build fails**: Run `docker compose build --no-cache`
4. **Can't connect**: Check firewall and port forwarding
5. **Slow performance**: Increase workers or resources

---

## 📚 More Documentation

- **DOCKER_DEPLOYMENT.md** - Complete Docker guide
- **README.md** - Full application documentation
- **USER_GUIDE.md** - User instructions
- **QUICKSTART.md** - 5-minute setup guide

---

## 💡 Pro Tips

1. **Use .env for all secrets** - Never hardcode
2. **Backup before updates** - Safety first
3. **Monitor logs regularly** - Catch issues early
4. **Test in dev first** - Don't break production
5. **Document changes** - Future you will thank you
6. **Use volumes for data** - Persist across restarts
7. **Set resource limits** - Prevent resource exhaustion
8. **Keep images updated** - Security patches
9. **Use health checks** - Automated monitoring
10. **Plan for scale** - Design for growth

---

**Quick Commands Summary**
```bash
# Start
docker compose up -d

# Stop
docker compose down

# Logs
docker compose logs -f

# Rebuild
docker compose up -d --build

# Backup
docker run --rm -v cut-optimizer_cut-optimizer-data:/data \
  -v $(pwd):/backup alpine tar czf /backup/backup.tar.gz -C /data .

# Health
curl http://localhost:5000/api/health
```

---

**Version 1.0.0** | January 2026 | Docker Quick Reference
