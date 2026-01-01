# 🚀 Complete Deployment Guide

## Overview

This guide covers deploying BetOnMe to production on AWS, Heroku, or your own server.

---

## Option 1: Deploy to Heroku (Easiest - 5 minutes)

### Prerequisites
- Heroku account (free at heroku.com)
- Git installed
- Heroku CLI installed

### Steps

**Step 1: Prepare app**
```bash
cd BetOnMe
git init
git add .
git commit -m "Initial commit"
```

**Step 2: Create Heroku app**
```bash
heroku login
heroku create betOnMe-prod
```

**Step 3: Add Procfile**
```bash
echo "web: gunicorn app_production:app" > Procfile
git add Procfile
git commit -m "Add Procfile"
```

**Step 4: Set environment variable**
```bash
heroku config:set FOOTBALL_DATA_API_KEY=your_api_key_here
```

**Step 5: Deploy**
```bash
git push heroku main
```

**Step 6: Open app**
```bash
heroku open
```

Your app is now live at: `https://betOnMe-prod.herokuapp.com`

---

## Option 2: Deploy with Docker (Recommended)

### Prerequisites
- Docker installed
- Docker Hub account (optional, for private registry)

### Steps

**Step 1: Build image**
```bash
docker build -t betOnMe:latest .
```

**Step 2: Run locally (test)**
```bash
docker run -p 5000:5000 \
  -e FOOTBALL_DATA_API_KEY=your_key \
  -e FLASK_ENV=production \
  betOnMe:latest
```

Visit: http://localhost:5000

**Step 3: Push to Docker Hub (optional)**
```bash
docker tag betOnMe:latest your_username/betOnMe:latest
docker push your_username/betOnMe:latest
```

**Step 4: Deploy with Docker Compose**
```bash
docker-compose up -d
```

View logs:
```bash
docker-compose logs -f web
```

Stop:
```bash
docker-compose down
```

---

## Option 3: Deploy to AWS EC2

### Prerequisites
- AWS account
- EC2 instance (t3.micro - free tier)
- SSH key pair

### Steps

**Step 1: Launch EC2 instance**
- Go to AWS Console → EC2
- Click "Launch Instance"
- Choose: Ubuntu 22.04 LTS
- Instance Type: t3.micro (free tier)
- Storage: 20 GB
- Security Group: Allow HTTP (80), HTTPS (443), SSH (22)
- Launch

**Step 2: Connect via SSH**
```bash
ssh -i your-key.pem ubuntu@your-instance-ip
```

**Step 3: Install dependencies**
```bash
sudo apt update
sudo apt install -y python3.10 python3-pip git nginx
```

**Step 4: Clone repository**
```bash
cd ~
git clone https://github.com/your-repo/BetOnMe.git
cd BetOnMe
```

**Step 5: Setup virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements_prod.txt
```

**Step 6: Set environment variables**
```bash
sudo nano .env
# Add: FOOTBALL_DATA_API_KEY=your_key
```

**Step 7: Install Gunicorn**
```bash
pip install gunicorn
```

**Step 8: Create systemd service**
```bash
sudo nano /etc/systemd/system/betOnMe.service
```

Add:
```ini
[Unit]
Description=BetOnMe API Server
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/BetOnMe
ExecStart=/home/ubuntu/BetOnMe/venv/bin/gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind 127.0.0.1:5000 \
    app_production:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Step 9: Enable service**
```bash
sudo systemctl daemon-reload
sudo systemctl enable betOnMe
sudo systemctl start betOnMe
sudo systemctl status betOnMe
```

**Step 10: Configure Nginx**
```bash
sudo nano /etc/nginx/sites-available/betOnMe
```

Add:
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
}
```

**Step 11: Enable Nginx**
```bash
sudo ln -s /etc/nginx/sites-available/betOnMe /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

**Step 12: Setup HTTPS (Let's Encrypt)**
```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

Your app is now live at: `https://your-domain.com`

---

## Option 4: Deploy to DigitalOcean

### Prerequisites
- DigitalOcean account
- Droplet (Ubuntu 22.04, Basic plan - $4/month)

### Steps

Same as AWS EC2 (steps 2-12 above)

**Quick Deploy with DigitalOcean App Platform:**
1. Go to DigitalOcean → App Platform
2. Connect GitHub repo
3. Select Branch: main
4. Environment: Python
5. Build Command: `pip install -r requirements_prod.txt`
6. Run Command: `gunicorn app_production:app`
7. Deploy

App is live on DigitalOcean's URL automatically

---

## Option 5: Deploy to Railway (Simple)

### Steps

**Step 1: Sign up at railway.app**

**Step 2: Connect GitHub**
- Link your GitHub account
- Select BetOnMe repo

**Step 3: Configure**
- Build command: (leave blank, auto-detected)
- Start command: `gunicorn app_production:app`
- PORT: 8000 (Railway default)

**Step 4: Add environment variable**
- Go to Variables
- Add: `FOOTBALL_DATA_API_KEY=your_key`

**Step 5: Deploy**
- Click "Deploy"
- Railway auto-deploys on git push

Visit: `https://your-app.railway.app`

---

## Production Checklist

- [ ] API key stored in environment variables (not in code)
- [ ] Database backups enabled
- [ ] HTTPS/SSL configured
- [ ] Monitoring & alerting setup
- [ ] Error logging configured
- [ ] Rate limiting enabled
- [ ] CORS properly configured
- [ ] Security headers added
- [ ] Performance optimized (CDN, caching)
- [ ] Documentation updated
- [ ] Admin dashboard created (optional)
- [ ] Automated tests passing
- [ ] Load testing done (>1000 req/min)

---

## Monitoring Setup

### CloudWatch (AWS)
```bash
pip install watchtower
```

### Sentry (Error Tracking)
```bash
pip install sentry-sdk
```

In `app_production.py`:
```python
import sentry_sdk
sentry_sdk.init("your-sentry-dsn")
```

### DigitalOcean Monitoring
- Enable Monitoring on droplet
- Create alerts for:
  - CPU > 80%
  - Memory > 85%
  - Disk > 90%

---

## Scaling Strategy

**Phase 1: Single Server (Month 1-3)**
- Single instance with Gunicorn
- SQLite database
- Suitable for: < 100 requests/min

**Phase 2: Separate DB (Month 3-6)**
- EC2 for app
- RDS PostgreSQL for database
- Suitable for: 100-1000 requests/min

**Phase 3: Load Balanced (Month 6+)**
- Load balancer (ELB/ALB)
- Multiple app servers
- RDS PostgreSQL
- Redis cache
- CDN for static files
- Suitable for: 1000+ requests/min

---

## Troubleshooting

**Problem: App crashes on startup**
```bash
# Check logs
docker logs betOnMe

# Check Heroku logs
heroku logs --tail

# Check systemd logs
sudo journalctl -u betOnMe -n 50
```

**Problem: Database connection error**
- Check DATABASE_URL environment variable
- Verify credentials
- Check security group/firewall rules

**Problem: Static files not loading**
- Run: `python manage.py collectstatic`
- Check STATIC_URL setting
- Verify CDN configuration

**Problem: High latency**
- Enable Redis caching
- Optimize database queries
- Enable gzip compression
- Use CDN for static files

---

## Cost Estimates

| Platform | Cost/Month | Scale |
|----------|-----------|-------|
| Heroku | $7 | Small |
| Railway | $5 | Small |
| DigitalOcean | $4-24 | Small-Medium |
| AWS Free Tier | $0-20 | Small |
| AWS Production | $50+ | Large |

---

## Security Hardening

**1. Environment Variables**
```python
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('FOOTBALL_DATA_API_KEY')
SECRET_KEY = os.getenv('SECRET_KEY')
```

**2. HTTPS Only**
```python
@app.before_request
def enforce_https():
    if not request.is_secure and not app.debug:
        url = request.url.replace('http://', 'https://', 1)
        return redirect(url, code=301)
```

**3. CORS Restrictions**
```python
CORS(app, origins=["https://yourdomain.com"])
```

**4. Rate Limiting**
```python
from flask_limiter import Limiter
limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/api/v1/bets/place', methods=['POST'])
@limiter.limit("10 per minute")
def place_bet():
    ...
```

**5. SQL Injection Prevention**
- Always use parameterized queries (SQLAlchemy does this)
- Never concatenate SQL strings

---

## What's Next?

1. ✅ Deploy to production
2. Setup monitoring & alerting
3. Create admin dashboard
4. Add user authentication
5. Implement WebSocket for live updates
6. Scale to multi-region setup

See: `MONITORING_GUIDE.md` for next steps
