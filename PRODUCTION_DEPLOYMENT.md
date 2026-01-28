# Production Deployment Guide
## Wood & Steel Workshoppe - Cut Optimizer

This guide covers deploying the Cut Optimizer in a production environment on a Linux server.

## Prerequisites

- Linux server (Ubuntu 20.04 LTS or newer recommended)
- Root or sudo access
- Domain name (optional, but recommended)
- Python 3.8+
- 2GB RAM minimum
- 10GB disk space minimum

## Step-by-Step Production Deployment

### 1. Prepare the Server

```bash
# Update system packages
sudo apt-get update
sudo apt-get upgrade -y

# Install required system packages
sudo apt-get install -y python3 python3-pip python3-venv nginx git
```

### 2. Create Application Directory

```bash
# Create directory
sudo mkdir -p /opt/cut-optimizer
sudo chown $USER:$USER /opt/cut-optimizer
cd /opt/cut-optimizer
```

### 3. Upload Application Files

Upload all application files to `/opt/cut-optimizer/`:
- app.py
- requirements.txt
- index.html
- README.md

Or clone from your repository:
```bash
git clone your-repo-url .
```

### 4. Set Up Python Virtual Environment

```bash
cd /opt/cut-optimizer

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install production server
pip install gunicorn
```

### 5. Configure Application for Production

Edit `app.py` and change:

```python
# Generate a secure secret key
# Run: python3 -c "import secrets; print(secrets.token_hex(32))"
app.config['SECRET_KEY'] = 'your-generated-secret-key-here'

# Disable debug mode
if __name__ == '__main__':
    app.run(debug=False, host='127.0.0.1', port=5000)
```

### 6. Create Application User

```bash
# Create dedicated user for running the application
sudo useradd -r -s /bin/false cut-optimizer

# Set permissions
sudo chown -R cut-optimizer:cut-optimizer /opt/cut-optimizer
sudo chmod -R 755 /opt/cut-optimizer
```

### 7. Set Up Systemd Service

```bash
# Copy service file
sudo cp cut-optimizer.service /etc/systemd/system/

# Edit service file to match your setup
sudo nano /etc/systemd/system/cut-optimizer.service

# Update these lines:
# WorkingDirectory=/opt/cut-optimizer
# Environment="PATH=/opt/cut-optimizer/venv/bin"
# ExecStart=/opt/cut-optimizer/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 app:app

# Reload systemd
sudo systemctl daemon-reload

# Enable service to start on boot
sudo systemctl enable cut-optimizer

# Start service
sudo systemctl start cut-optimizer

# Check status
sudo systemctl status cut-optimizer
```

### 8. Configure Nginx

```bash
# Copy Nginx configuration
sudo cp nginx-cut-optimizer.conf /etc/nginx/sites-available/cut-optimizer

# Edit configuration
sudo nano /etc/nginx/sites-available/cut-optimizer
# Update server_name with your domain or IP address

# Enable site
sudo ln -s /etc/nginx/sites-available/cut-optimizer /etc/nginx/sites-enabled/

# Test Nginx configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

### 9. Configure Firewall

```bash
# Allow HTTP and HTTPS
sudo ufw allow 'Nginx Full'
sudo ufw enable
```

### 10. Set Up SSL Certificate (Recommended)

Using Let's Encrypt (free SSL certificate):

```bash
# Install Certbot
sudo apt-get install -y certbot python3-certbot-nginx

# Obtain certificate (replace with your domain)
sudo certbot --nginx -d your-domain.com

# Certbot will automatically configure Nginx for HTTPS
# Certificate will auto-renew
```

### 11. Initialize Database

```bash
# Run as the application user
sudo -u cut-optimizer /opt/cut-optimizer/venv/bin/python /opt/cut-optimizer/app.py &
sleep 5
# Kill the process after database is created
pkill -f "python /opt/cut-optimizer/app.py"

# Restart the service
sudo systemctl restart cut-optimizer
```

### 12. Change Default Admin Password

1. Access the application via browser
2. Login with admin/admin123
3. Create a new admin user with a strong password
4. Delete or disable the default admin account

## Security Hardening

### 1. Secure Secret Key

Generate a strong secret key:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Update `app.py` with the generated key.

### 2. Database Permissions

```bash
sudo chown cut-optimizer:cut-optimizer /opt/cut-optimizer/cut_optimizer.db
sudo chmod 600 /opt/cut-optimizer/cut_optimizer.db
```

### 3. Enable Fail2Ban (Optional)

```bash
sudo apt-get install -y fail2ban

# Create custom filter for failed logins
sudo nano /etc/fail2ban/filter.d/cut-optimizer.conf
```

Add:
```ini
[Definition]
failregex = ^.*Invalid credentials.*from <HOST>$
ignoreregex =
```

```bash
# Configure jail
sudo nano /etc/fail2ban/jail.local
```

Add:
```ini
[cut-optimizer]
enabled = true
port = http,https
filter = cut-optimizer
logpath = /var/log/nginx/cut-optimizer-error.log
maxretry = 5
bantime = 3600
```

```bash
sudo systemctl restart fail2ban
```

### 4. Regular Updates

```bash
# Create update script
sudo nano /opt/cut-optimizer/update.sh
```

Add:
```bash
#!/bin/bash
cd /opt/cut-optimizer
source venv/bin/activate
git pull
pip install -r requirements.txt
sudo systemctl restart cut-optimizer
```

```bash
sudo chmod +x /opt/cut-optimizer/update.sh
```

## Backup Strategy

### 1. Database Backup

Create backup script:
```bash
sudo nano /opt/cut-optimizer/backup.sh
```

Add:
```bash
#!/bin/bash
BACKUP_DIR="/opt/cut-optimizer/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
cp /opt/cut-optimizer/cut_optimizer.db "$BACKUP_DIR/cut_optimizer_$DATE.db"

# Keep only last 30 days of backups
find $BACKUP_DIR -name "*.db" -mtime +30 -delete
```

```bash
sudo chmod +x /opt/cut-optimizer/backup.sh

# Add to crontab for daily backups
sudo crontab -e
```

Add:
```
0 2 * * * /opt/cut-optimizer/backup.sh
```

### 2. Full Application Backup

```bash
# Backup entire application directory
sudo tar -czf /backups/cut-optimizer-$(date +%Y%m%d).tar.gz /opt/cut-optimizer
```

## Monitoring

### 1. View Application Logs

```bash
# Real-time logs
sudo journalctl -u cut-optimizer -f

# Last 100 lines
sudo journalctl -u cut-optimizer -n 100

# Logs from today
sudo journalctl -u cut-optimizer --since today
```

### 2. Monitor Resource Usage

```bash
# CPU and memory usage
sudo systemctl status cut-optimizer

# Detailed stats
ps aux | grep gunicorn
```

### 3. Nginx Logs

```bash
# Access logs
sudo tail -f /var/log/nginx/cut-optimizer-access.log

# Error logs
sudo tail -f /var/log/nginx/cut-optimizer-error.log
```

## Performance Tuning

### 1. Gunicorn Workers

Adjust worker count based on CPU cores:
```python
# Formula: (2 x CPU cores) + 1
# For 2 CPU cores: 5 workers
gunicorn -w 5 -b 127.0.0.1:5000 app:app
```

### 2. Database Optimization

For better performance with many users:
```bash
# Consider upgrading to PostgreSQL
pip install psycopg2-binary

# Update app.py
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@localhost/cut_optimizer'
```

### 3. Nginx Caching

Add to Nginx configuration:
```nginx
# Cache configuration
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=cut_optimizer_cache:10m max_size=100m inactive=60m use_temp_path=off;

location /api {
    proxy_cache cut_optimizer_cache;
    proxy_cache_valid 200 5m;
    # ... rest of proxy settings
}
```

## Troubleshooting

### Service Won't Start

```bash
# Check service status
sudo systemctl status cut-optimizer

# Check logs for errors
sudo journalctl -u cut-optimizer -n 50

# Check if port is already in use
sudo netstat -tulpn | grep 5000

# Verify Python environment
sudo -u cut-optimizer /opt/cut-optimizer/venv/bin/python --version
```

### 502 Bad Gateway

```bash
# Service not running
sudo systemctl start cut-optimizer

# Check if application is listening
curl http://127.0.0.1:5000/api/health

# Verify Nginx proxy_pass address matches
sudo nginx -t
```

### Database Locked

```bash
# Stop service
sudo systemctl stop cut-optimizer

# Check for locks
fuser /opt/cut-optimizer/cut_optimizer.db

# Restart service
sudo systemctl start cut-optimizer
```

## Maintenance Tasks

### Weekly
- Review logs for errors
- Check disk space
- Monitor user activity

### Monthly
- Update system packages
- Review and update SSL certificates
- Test backup restoration
- Review user accounts

### Quarterly
- Update application dependencies
- Security audit
- Performance review
- Capacity planning

## Support

For production issues:
1. Check logs first
2. Review this guide
3. Consult README.md
4. Contact system administrator

---

**Remember**: Always test changes in a staging environment before applying to production!
