# Deployment Guide: React + FastAPI + MongoDB on AWS EC2

## Table of Contents
1. [Git Setup](#git-setup)
2. [EC2 Instance Setup](#ec2-instance-setup)
3. [Deploy Project](#deploy-project)
4. [Domain & SSL (Optional)](#domain--ssl-optional)

---

## Git Setup

### Step 1: Initialize Git Repository Locally

```bash
cd c:\Users\Super\OneDrive\Desktop\projects
git init
git add .
git commit -m "Initial commit: React + FastAPI + MongoDB full stack"
```

### Step 2: Create Repository on GitHub

1. Go to https://github.com/new
2. Create a **New Repository**
   - Name: `fastapi-react-mongo` (or your preference)
   - Description: `Full stack app: React frontend, FastAPI backend, MongoDB database`
   - Select: **Public** or **Private**
   - Click **Create Repository**

### Step 3: Connect Local Repository to GitHub

```bash
# Set remote URL (replace USERNAME and REPO_NAME)
git remote add origin https://github.com/USERNAME/fastapi-react-mongo.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

### Step 4: Generate SSH Key (Optional but Recommended for EC2)

```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"

# Display public key
cat ~/.ssh/id_ed25519.pub
```

Add this to GitHub: Settings → SSH and GPG keys → New SSH key

---

## EC2 Instance Setup

### Step 1: Launch EC2 Instance

1. Go to [AWS Console](https://console.aws.amazon.com) → EC2
2. Click **Launch Instances**
3. **AMI Selection**: Choose **Ubuntu 22.04 LTS** (free tier eligible)
4. **Instance Type**: 
   - Development: `t2.micro` (free tier)
   - Production: `t2.small` or `t3.small`
5. **Network Settings**:
   - Create new security group
   - Allow HTTP (port 80)
   - Allow HTTPS (port 443)
   - Allow SSH (port 22)
6. **Storage**: 30GB (free tier includes 30GB)
7. Click **Launch**

### Step 2: Download Key Pair

When prompted:
- Create new key pair
- Name: `fastapi-react-key`
- Type: `.pem`
- Save to safe location (you'll need this to SSH)

### Step 3: Connect to EC2 Instance

```bash
# Set proper permissions on key file
chmod 400 path\to\fastapi-react-key.pem

# SSH into instance (replace INSTANCE_IP)
ssh -i path\to\fastapi-react-key.pem ubuntu@INSTANCE_IP

# Find INSTANCE_IP in AWS Console under "Instance Details"
```

---

## Deploy Project

### Step 1: Install Dependencies on EC2

```bash
# Update system
sudo apt update
sudo apt upgrade -y

# Install Docker and Docker Compose
sudo apt install -y docker.io docker-compose

# Add ubuntu user to docker group (avoid sudo)
sudo usermod -aG docker ubuntu

# Verify installation
docker --version
docker compose --version

# Logout and login for group changes to take effect
exit
ssh -i path\to\fastapi-react-key.pem ubuntu@INSTANCE_IP
```

### Step 2: Clone Your Repository

```bash
# Clone from GitHub
git clone https://github.com/USERNAME/fastapi-react-mongo.git
cd fastapi-react-mongo

# OR use SSH (if you set up SSH key)
git clone git@github.com:USERNAME/fastapi-react-mongo.git
cd fastapi-react-mongo
```

### Step 3: Create .env File on EC2

```bash
# Create .env in backend directory
nano backend/.env
```

Add this content (update values):

```env
MONGODB_URI=mongodb://mongodb:27017
DATABASE_NAME=fastapi_react_app
FASTAPI_ENV=production
```

Save: `Ctrl+X` → `Y` → `Enter`

### Step 4: Update Docker Compose for Production

```bash
nano docker-compose.yml
```

Update backend service to remove volume mount:

```yaml
backend:
  build:
    context: ./backend
    dockerfile: Dockerfile
  container_name: fastapi-react-mongo-backend
  restart: always
  depends_on:
    - mongodb
  environment:
    - MONGODB_URI=mongodb://mongodb:27017
    - DATABASE_NAME=fastapi_react_app
  ports:
    - '8000:8000'
  # Remove this volume line:
  # volumes:
  #   - ./backend/app:/app/app
```

Remove the `version` field (deprecated warning):

```yaml
# DELETE THIS LINE:
# version: '3.9'

services:
  ...
```

### Step 5: Build and Run Containers

```bash
# Build production images
docker compose build

# Start containers in background
docker compose up -d

# Check status
docker compose ps

# View logs
docker logs fastapi-react-mongo-backend
docker logs fastapi-react-mongo-frontend
docker logs fastapi-react-mongo-db
```

### Step 6: Test Services

```bash
# Test Backend API
curl http://localhost:8000/docs

# Test Frontend (in browser)
# http://YOUR_INSTANCE_IP:5173

# Test MongoDB
docker exec fastapi-react-mongo-db mongosh --eval "show databases"
```

---

## Domain & SSL (Optional)

### Step 1: Get a Domain

Options:
- Route 53 (AWS)
- Namecheap
- GoDaddy
- Any domain registrar

### Step 2: Point Domain to EC2

Update DNS A record to point to your EC2 **Elastic IP** (allocate from EC2 dashboard):

```
yourdomain.com  A  YOUR_ELASTIC_IP
```

### Step 3: Set Up NGINX Reverse Proxy (Optional)

```bash
sudo apt install -y nginx

# Configure NGINX
sudo nano /etc/nginx/sites-available/default
```

Replace content:

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Frontend
    location / {
        proxy_pass http://localhost:5173;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
# Test and restart NGINX
sudo nginx -t
sudo systemctl restart nginx
```

### Step 4: Install SSL Certificate (Let's Encrypt)

```bash
sudo apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (already configured)
sudo systemctl status certbot.timer
```

---

## Maintenance

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f fastapi-react-mongo-backend
```

### Update Code from Git

```bash
cd ~/fastapi-react-mongo
git pull origin main
docker compose down
docker compose up --build -d
```

### Backup MongoDB Data

```bash
docker exec fastapi-react-mongo-db mongodump --out /backup
docker cp fastapi-react-mongo-db:/backup ./backup
```

### Stop/Start Services

```bash
# Stop all
docker compose down

# Start all
docker compose up -d

# Restart all
docker compose restart
```

---

## Troubleshooting

### Services Won't Start

```bash
# Check docker daemon
sudo systemctl status docker
sudo systemctl start docker

# Check logs
docker compose logs
```

### Port Already in Use

```bash
# Find process using port
sudo lsof -i :8000
sudo lsof -i :5173

# Kill process
sudo kill -9 PID
```

### MongoDB Connection Issues

```bash
# Test connection
docker exec fastapi-react-mongo-db mongosh --eval "db.adminCommand('ping')"
```

### Frontend Shows 404

```bash
# Rebuild frontend
docker compose down
docker compose build --no-cache
docker compose up -d
```

---

## Security Checklist

- [ ] Change MongoDB default port (not exposed on EC2)
- [ ] Use environment variables for secrets (`.env`)
- [ ] Enable HTTPS with Let's Encrypt
- [ ] Configure firewall (security groups)
- [ ] Regular backups of MongoDB
- [ ] Keep Docker images updated: `docker pull IMAGE_NAME`
- [ ] Use strong passwords

---

## Cost Estimation (AWS)

| Component | Type | Cost/Month |
|-----------|------|-----------|
| EC2 t2.micro | Compute | $0 (1 year free) |
| EC2 t2.small | Compute | ~$10 |
| Data transfer | Out | ~$1 per GB |
| Elastic IP | Static IP | $0 (if attached) |
| RDS (if used) | Database | ~$15+ |

**Free Tier**: Covers 1 `t2.micro` instance for 12 months

---

## Next Steps

1. ✅ Push code to GitHub
2. ✅ Launch EC2 instance
3. ✅ Clone repo on EC2
4. ✅ Run with Docker Compose
5. ✅ Set up domain & SSL
6. ✅ Monitor and maintain

Good luck! 🚀
