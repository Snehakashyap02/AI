# Deployment Guide - AI LifeOS

## Local Development Deployment

### Prerequisites
- Python 3.8+
- pip
- Git (optional)

### Installation Steps

1. **Clone/Download Project**
   ```bash
   cd path/to/project
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Activate
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run Application**
   ```bash
   python run.py
   ```

5. **Access**
   ```
   http://localhost:5000
   ```

---

## Production Deployment

### Option 1: Gunicorn + Nginx

#### Install Gunicorn
```bash
pip install gunicorn
```

#### Start with Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

#### Nginx Configuration (`/etc/nginx/sites-available/lifeOS`)
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /path/to/app/static;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/lifeOS /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

### Option 2: Docker Deployment

#### Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=run.py
ENV FLASK_ENV=production

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "run:app"]
```

#### Docker Compose (`docker-compose.yml`)
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=your-secret-key
    volumes:
      - ./uploads:/app/uploads
      - ./lifeOS.db:/app/lifeOS.db
    command: gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

Build and run:
```bash
docker-compose up -d
```

### Option 3: Heroku Deployment

#### Procfile
```
web: gunicorn run:app
```

#### Deploy
```bash
heroku login
heroku create your-app-name
git push heroku main
```

### Option 4: PythonAnywhere

1. Sign up at pythonyanywhere.com
2. Upload project files
3. Create virtual environment
4. Set up WSGI configuration
5. Configure domain

---

## Security Configuration

### 1. Update Secret Key
```python
# config.py
import os
SECRET_KEY = os.environ.get('SECRET_KEY') or os.urandom(24).hex()
```

### 2. Enable HTTPS
```python
# config.py
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
```

### 3. Environment Variables
Create `.env` file:
```env
FLASK_ENV=production
SECRET_KEY=your-very-secure-key
DATABASE_URL=postgresql://user:password@host/dbname
```

### 4. Database Backup
```bash
# Daily backup script
#!/bin/bash
BACKUP_DIR="/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
cp /path/to/lifeOS.db $BACKUP_DIR/lifeOS_$TIMESTAMP.db
```

---

## Performance Optimization

### 1. Database Optimization
```python
# In models, add indexes
from app import db

class Task(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True)
    deadline = db.Column(db.DateTime, index=True)
    status = db.Column(db.String(20), index=True)
```

### 2. Caching Strategy
```python
# In routes
from flask import cache

@app.route('/api/data')
@cache.cached(timeout=300)  # 5 minutes
def get_data():
    return jsonify(data)
```

### 3. Database Connection Pooling
```python
# config.py
SQLALCHEMY_ENGINE_OPTIONS = {
    'pool_size': 10,
    'pool_recycle': 3600,
    'pool_pre_ping': True,
}
```

### 4. Static File Optimization
```python
# In production, use CDN for static files
STATIC_URL = 'https://cdn.example.com/static/'
```

---

## Monitoring & Logging

### 1. Application Logging
```python
# In run.py
import logging

logging.basicConfig(
    filename='lifeOS.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### 2. Error Tracking
```bash
pip install sentry-sdk
```

```python
# In app/__init__.py
import sentry_sdk
sentry_sdk.init("your-sentry-dsn")
```

### 3. Performance Monitoring
```bash
pip install flask-debugtoolbar  # Development only
```

---

## Backup & Recovery

### Automated Backup Script
```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups/lifeOS"
mkdir -p $BACKUP_DIR

# Daily backup
TIMESTAMP=$(date +"%Y%m%d")
cp /path/to/lifeOS.db $BACKUP_DIR/lifeOS_$TIMESTAMP.db

# Keep only last 30 days
find $BACKUP_DIR -name "lifeOS_*" -mtime +30 -delete

# Upload to cloud (optional)
aws s3 sync $BACKUP_DIR s3://my-backups/lifeOS/
```

Schedule with cron:
```bash
0 2 * * * /path/to/backup.sh
```

### Recovery
```bash
# Restore from backup
cp /backups/lifeOS/lifeOS_20260101.db /path/to/lifeOS.db
```

---

## Scaling Strategies

### 1. Database Scaling
- Use PostgreSQL instead of SQLite for production
- Implement read replicas
- Archive old data regularly

### 2. Application Scaling
- Run multiple Gunicorn workers
- Use load balancer (Nginx, HAProxy)
- Implement caching layer (Redis)

### 3. File Storage
- Move uploads to cloud (AWS S3, Google Cloud)
- Implement CDN for static assets

---

## Troubleshooting Deployment

### Port in Use
```bash
# Find process using port 5000
lsof -i :5000
kill -9 <PID>
```

### Permission Errors
```bash
# Fix directory permissions
chmod -R 755 /path/to/app
```

### Database Locked
```bash
# Remove lock file
rm lifeOS.db-journal
```

### Module Not Found
```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall
```

---

## Health Checks

### Add Health Check Endpoint
```python
@app.route('/health')
def health():
    try:
        db.session.execute('SELECT 1')
        return {'status': 'healthy'}, 200
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)}, 500
```

### Monitor with Service
```ini
# systemd service file
[Unit]
Description=AI LifeOS
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/path/to/app
ExecStart=/path/to/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 run:app
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable lifeOS
sudo systemctl start lifeOS
```

---

## Maintenance Tasks

### Weekly
- Review error logs
- Check database size
- Monitor disk space

### Monthly
- Update dependencies: `pip install -r requirements.txt --upgrade`
- Archive old records
- Review access logs

### Quarterly
- Security audit
- Performance review
- Backup integrity check

---

## Support & Issues

For deployment issues:
1. Check application logs
2. Verify dependencies installed
3. Review configuration files
4. Check system resources
5. Test with direct Python run

---

## Next Steps

1. Choose deployment method
2. Follow installation steps
3. Configure security settings
4. Set up monitoring
5. Implement backup strategy
6. Document your setup

For more info, see README.md
